#!/usr/bin/env python3
"""Fail-closed allowlist and privacy verification for the public Git tree."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path, PurePosixPath


ALLOWED_PATHS = {
    ".github/workflows/ci.yml",
    ".gitleaks.toml",
    ".gitignore",
    "AGENTS.md",
    "LICENSE",
    "README.md",
    "SECURITY.md",
    "SKILL.md",
    "agents/openai.yaml",
    "docs/HANDOFF.md",
    "docs/adr/0001-history-free-public-release.md",
    "docs/adr/README.md",
    "docs/specs/README.md",
    "docs/specs/public-release/design.md",
    "docs/specs/public-release/requirements.md",
    "docs/specs/public-release/tasks.md",
    "references/editorial-protocol.md",
    "scripts/normalize_transcript.py",
    "scripts/transcribe_bilibili.py",
    "scripts/validate_article.py",
    "scripts/verify_public_release.py",
    "tests/test_documented_privacy.py",
    "tests/test_normalize_transcript.py",
    "tests/test_public_release.py",
    "tests/test_transcribe_bilibili.py",
    "tests/test_validate_article.py",
}
FORBIDDEN_PARTS = {".project-memory", "__pycache__", ".pytest_cache", ".venv", ".env"}
FORBIDDEN_SUFFIXES = {
    ".mp3",
    ".m4a",
    ".wav",
    ".webm",
    ".mp4",
    ".mkv",
    ".srt",
    ".vtt",
    ".ass",
    ".sqlite",
    ".db",
    ".log",
    ".bak",
    ".pyc",
}
SYNTHETIC_BVIDS = {"BV1AbC2dE3fG"}
PERSONAL_PATH_RE = re.compile(
    (r"/" + "Users" + r"/[A-Za-z0-9._-]+/")
    + "|"
    + (r"/" + "home" + r"/[A-Za-z0-9._-]+/")
    + "|"
    + (r"[A-Za-z]:\\" + "Users" + r"\\[^\\]+\\")
)
QUERY_URL_RE = re.compile(r"https?://[^\s<>()]+\?[^\s<>()]+")
BVID_RE = re.compile(r"\bBV[0-9A-Za-z]{10}\b")


def verify_tree(
    root: Path,
    *,
    tracked_paths: set[str],
    allowed_paths: set[str] = ALLOWED_PATHS,
    content_by_path: dict[str, bytes] | None = None,
    modes_by_path: dict[str, str] | None = None,
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    lowered: dict[str, str] = {}
    for raw_path in sorted(tracked_paths):
        pure = PurePosixPath(raw_path)
        if pure.is_absolute() or ".." in pure.parts:
            findings.append({"code": "unsafe_path", "path": raw_path})
            continue
        folded = raw_path.casefold()
        if folded in lowered and lowered[folded] != raw_path:
            findings.append({"code": "case_collision", "path": raw_path})
        lowered[folded] = raw_path
        if raw_path not in allowed_paths:
            findings.append({"code": "unexpected_file", "path": raw_path})
        if any(part in FORBIDDEN_PARTS for part in pure.parts) or pure.suffix.lower() in FORBIDDEN_SUFFIXES:
            findings.append({"code": "forbidden_path", "path": raw_path})

        if content_by_path is None:
            full_path = root / pure
            if full_path.is_symlink() or not full_path.is_file():
                findings.append({"code": "unsafe_file_type", "path": raw_path})
                continue
            content = full_path.read_bytes()
        else:
            if modes_by_path is None or modes_by_path.get(raw_path) not in {"100644", "100755"}:
                findings.append({"code": "unsafe_file_type", "path": raw_path})
                continue
            content = content_by_path[raw_path]
        if len(content) > 1_000_000:
            findings.append({"code": "oversized_file", "path": raw_path})
            continue
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            findings.append({"code": "non_utf8_or_unreadable", "path": raw_path})
            continue
        if PERSONAL_PATH_RE.search(text):
            findings.append({"code": "personal_path", "path": raw_path})
        if QUERY_URL_RE.search(text):
            findings.append({"code": "query_url", "path": raw_path})
        for bvid in BVID_RE.findall(text):
            if bvid not in SYNTHETIC_BVIDS:
                findings.append({"code": "real_bvid", "path": raw_path})
                break

    for missing in sorted(allowed_paths - tracked_paths):
        findings.append({"code": "missing_allowed_file", "path": missing})
    return findings


def git_index_snapshot(root: Path) -> tuple[dict[str, bytes], dict[str, str]]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--stage", "-z"],
        check=True,
        capture_output=True,
    )
    contents: dict[str, bytes] = {}
    modes: dict[str, str] = {}
    for record in result.stdout.split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        mode, _object_id, stage = metadata.split(b" ", 2)
        if stage != b"0":
            raise RuntimeError("unmerged Git index entry")
        path = raw_path.decode("utf-8")
        blob = subprocess.run(
            ["git", "-C", str(root), "show", f":{path}"],
            check=True,
            capture_output=True,
        ).stdout
        contents[path] = blob
        modes[path] = mode.decode("ascii")
    return contents, modes


def verify_git_index(
    root: Path, *, allowed_paths: set[str] = ALLOWED_PATHS
) -> list[dict[str, str]]:
    contents, modes = git_index_snapshot(root)
    return verify_tree(
        root,
        tracked_paths=set(contents),
        allowed_paths=allowed_paths,
        content_by_path=contents,
        modes_by_path=modes,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify the exact public release tree.")
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    findings = verify_git_index(root)
    if findings:
        for finding in findings:
            print(f"{finding['code']}: {finding['path']}")
        raise SystemExit(1)
    print(f"public release verified: {len(ALLOWED_PATHS)} allowlisted files")


if __name__ == "__main__":
    main()
