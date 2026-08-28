#!/usr/bin/env python3
"""Normalize subtitle/ASR text before editorial processing."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from opencc import OpenCC


SEQUENCE_RE = re.compile(r"^\s*\d+\s*$")
TIMESTAMP_RE = re.compile(
    r"^\s*(?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{3}\s*-->\s*"
    r"(?:\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{3}.*$"
)


def normalize_text(text: str) -> str:
    converter = OpenCC("t2s")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    kept: list[str | None] = []
    for raw in lines:
        line = raw.strip()
        if SEQUENCE_RE.fullmatch(line) or TIMESTAMP_RE.fullmatch(line):
            continue
        if not line:
            if kept and kept[-1] is not None:
                kept.append(None)
            continue
        kept.append(converter.convert(line))

    paragraphs: list[str] = []
    current: list[str] = []
    for item in kept:
        if item is None:
            if current:
                paragraphs.append(" ".join(current))
                current = []
        else:
            current.append(item)
    if current:
        paragraphs.append(" ".join(current))
    return "\n\n".join(paragraphs).strip()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove subtitle counters/timestamps and convert Chinese to Simplified."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        normalize_text(args.input.read_text(encoding="utf-8")), encoding="utf-8"
    )
    print(args.output)


if __name__ == "__main__":
    main()
