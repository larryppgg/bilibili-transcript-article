from pathlib import Path
import importlib.util


SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_article.py"
spec = importlib.util.spec_from_file_location("validate_article", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def test_accepts_simplified_chinese_article_with_summary_and_chapters():
    article = """# 标题

## 摘要

这是摘要，概括核心内容。

## 一、第一章

这是完整的文章段落，保留原意，不包含原始转录行号。

## 二、第二章

这是另一个完整段落。
"""

    findings = module.validate(article)

    assert findings == []


def test_rejects_traditional_chinese_missing_summary_and_raw_line_numbering():
    article = """# 標題

1
這是逐行轉錄。
2
這仍然是逐行轉錄。
"""

    findings = module.validate(article)

    codes = {item["code"] for item in findings}
    assert {"traditional_chinese", "missing_summary", "missing_chapters", "raw_line_numbers"} <= codes
