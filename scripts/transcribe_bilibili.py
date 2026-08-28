#!/usr/bin/env python3
"""Fetch Bilibili audio and create timestamped Simplified-Chinese ASR."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from faster_whisper import WhisperModel
from opencc import OpenCC


STRICT_BVID_RE = re.compile(r"BV[0-9A-Za-z]{10}")
VIDEO_PATH_RE = re.compile(r"/video/(BV[0-9A-Za-z]{10})/?")
ALLOWED_HOSTS = {"bilibili.com", "www.bilibili.com", "m.bilibili.com"}
ALLOWED_BROWSERS = ("chrome", "chromium", "brave", "edge", "firefox", "safari")


def canonical_source(source: str) -> tuple[str, str]:
    """Return a strict BVID and query-free canonical Bilibili URL."""
    if source != source.strip() or any(ord(char) < 32 for char in source):
        raise ValueError("source 包含空白或控制字符")
    if STRICT_BVID_RE.fullmatch(source):
        return source, f"https://www.bilibili.com/video/{source}/"

    parsed = urlsplit(source)
    if parsed.scheme != "https":
        raise ValueError("只允许 HTTPS Bilibili 视频链接")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("链接不得包含 userinfo")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("链接端口无效") from exc
    if port is not None:
        raise ValueError("链接不得包含显式端口")
    if (parsed.hostname or "").lower() not in ALLOWED_HOSTS:
        raise ValueError("只允许 Bilibili 官方域名")
    if parsed.fragment:
        raise ValueError("链接不得包含 fragment")
    match = VIDEO_PATH_RE.fullmatch(parsed.path)
    if not match:
        raise ValueError("只允许 /video/<BVID> 视频路径")
    bvid = match.group(1)
    canonical_url = f"https://www.bilibili.com/video/{bvid}/"
    query = parse_qs(parsed.query, keep_blank_values=True)
    if "p" in query:
        page_values = query["p"]
        if len(page_values) != 1 or not re.fullmatch(r"[1-9][0-9]{0,3}", page_values[0]):
            raise ValueError("分P参数 p 必须是 1 到 9999 的整数")
        canonical_url += f"?p={page_values[0]}"
    return bvid, canonical_url


def bvid_from(source: str) -> str:
    return canonical_source(source)[0]


def run(command: list[str]) -> None:
    result = subprocess.run(command, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"yt-dlp 失败（退出码 {result.returncode}）；请只在私有终端中手动调试"
        ) from None


def download_command(
    *, canonical_url: str, browser: str, output_template: Path
) -> list[str]:
    return [
        "yt-dlp",
        "--ignore-config",
        "--cookies-from-browser",
        browser,
        "--no-playlist",
        "--no-overwrites",
        "--no-part",
        "--quiet",
        "--no-warnings",
        "-x",
        "--audio-format",
        "mp3",
        "--audio-quality",
        "5",
        "-o",
        str(output_template),
        "--",
        canonical_url,
    ]


def prepare_output_dir(path: Path | None, bvid: str) -> Path:
    if path is None:
        output_dir = Path(tempfile.mkdtemp(prefix=f"bili-{bvid}-"))
        output_dir.chmod(0o700)
        return output_dir

    output_dir = path.expanduser()
    if output_dir.is_symlink():
        raise ValueError("output directory must not be a symlink")
    if output_dir.exists():
        raise FileExistsError("output directory must not already exist")

    parent = output_dir.parent.resolve(strict=True)
    parent_info = parent.stat()
    parent_mode = stat.S_IMODE(parent_info.st_mode)
    if parent_info.st_uid != os.getuid() and not (parent_mode & stat.S_ISVTX):
        raise PermissionError("output parent must be owned by current user or sticky")
    if parent_mode & 0o022 and not (parent_mode & stat.S_ISVTX):
        raise PermissionError("output parent must not be group/world writable")
    output_dir = parent / output_dir.name
    output_dir.mkdir(mode=0o700)
    output_dir.chmod(0o700)
    return output_dir


def write_private_text(path: Path, text: str) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(path, flags, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        handle.write(text)


def validate_audio_input(path: Path) -> None:
    if path.is_symlink():
        raise ValueError("audio input must not be a symlink")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("audio input must be a regular file")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bilibili URL to timestamped local ASR.")
    parser.add_argument("source")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--browser", choices=ALLOWED_BROWSERS, default="chrome")
    parser.add_argument("--model", default="small")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--audio", type=Path, help="Reuse an existing local audio file")
    args = parser.parse_args()

    bvid, canonical_url = canonical_source(args.source)
    output_dir = prepare_output_dir(args.output_dir, bvid)
    audio = args.audio.expanduser() if args.audio else output_dir / f"{bvid}.mp3"
    if args.audio:
        validate_audio_input(audio)
    else:
        run(
            download_command(
                canonical_url=canonical_url,
                browser=args.browser,
                output_template=output_dir / f"{bvid}.%(ext)s",
            )
        )
    if not audio.exists():
        raise FileNotFoundError(f"找不到音频输出：{audio}")
    if not args.audio:
        validate_audio_input(audio)
        audio.chmod(0o600)

    converter = OpenCC("t2s")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(audio), language=args.language, beam_size=5)
    rows = []
    for segment in segments:
        text = converter.convert(segment.text.strip())
        if text:
            rows.append({"start": round(segment.start, 3), "end": round(segment.end, 3), "text": text})

    transcript_path = output_dir / f"{bvid}.asr.json"
    text_path = output_dir / f"{bvid}.simplified.txt"
    write_private_text(
        transcript_path,
        json.dumps(
            {
                "source": canonical_url,
                "bvid": bvid,
                "method": "faster-whisper-local",
                "model": args.model,
                "language": info.language,
                "duration": info.duration,
                "segments": rows,
            },
            ensure_ascii=False,
            indent=2,
        ),
    )
    write_private_text(text_path, "\n".join(row["text"] for row in rows))
    print(
        json.dumps(
            {
                "segments": len(rows),
                "output_dir": str(output_dir),
                "json": str(transcript_path),
                "text": str(text_path),
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
