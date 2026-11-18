#!/usr/bin/env python3
"""Validate the non-negotiable shape of a finalized transcript article."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from opencc import OpenCC


def validate(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    converter = OpenCC("t2s")
    if converter.convert(text) != text:
        findings.append({"code": "traditional_chinese", "message": "仍含可转换的繁体中文"})

    headings = re.findall(r"(?m)^##\s+(.+?)\s*$", text)
    if not any(re.match(r"^摘要(?:\s|$)", heading) for heading in headings):
        findings.append({"code": "missing_summary", "message": "缺少二级标题“摘要”"})
    sections = re.split(r"(?m)^##[ \t]+([^\n]+)\n?", text)
    auxiliary = re.compile(r"^(?:摘要(?:\s|$)|待真人确认|校对状态)")
    if not any(body.strip() and not auxiliary.match(heading.strip())
               for heading, body in zip(sections[1::2], sections[2::2])):
        findings.append({"code": "missing_chapters", "message": "缺少有正文的主题章节"})

    if re.search(r"(?m)^\s*\d+\s*$", text):
        findings.append({"code": "raw_line_numbers", "message": "仍含独立的原始行序号"})
    if re.search(r"(?m)^.*\d{1,2}:\d{2}[,.]\d{3}\s*-->.*$", text):
        findings.append({"code": "raw_timestamps", "message": "正文仍含原始字幕时间轴"})

    nonblank = [line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")]
    if len(nonblank) >= 20 and sum(len(line) < 15 for line in nonblank) / len(nonblank) > 0.55:
        findings.append({"code": "fragmented_lines", "message": "正文仍像逐行转录，未充分文章化"})

    if re.search(r"人工校对(?:已)?(?:完成|通过)", text) and "真人校对者" not in text:
        findings.append(
            {
                "code": "false_human_review_claim",
                "message": "没有真人校对者信息，不得宣称人工校对完成",
            }
        )
    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a finalized Simplified-Chinese article.")
    parser.add_argument("article", type=Path)
    args = parser.parse_args()
    findings = validate(args.article.read_text(encoding="utf-8"))
    print(json.dumps({"ok": not findings, "findings": findings}, ensure_ascii=False, indent=2))
    raise SystemExit(1 if findings else 0)


if __name__ == "__main__":
    main()
