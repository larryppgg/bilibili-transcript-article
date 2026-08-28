from pathlib import Path
import importlib.util


SCRIPT = Path(__file__).parents[1] / "scripts" / "normalize_transcript.py"
spec = importlib.util.spec_from_file_location("normalize_transcript", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def test_removes_srt_sequence_numbers_and_timestamps_but_keeps_content_numbers():
    source = """1
00:00:01,000 --> 00:00:03,000
过去140天里，我建立了一个助理。

2
00:00:04.000 --> 00:00:06.000
它整理了11GB数据。
"""

    result = module.normalize_text(source)

    assert "00:00" not in result
    assert "\n1\n" not in f"\n{result}\n"
    assert "\n2\n" not in f"\n{result}\n"
    assert "140天" in result
    assert "11GB" in result


def test_converts_traditional_chinese_to_simplified():
    result = module.normalize_text("過去140天裡，我創建了一個虛擬助理。")

    assert result == "过去140天里，我创建了一个虚拟助理。"


def test_preserves_paragraph_boundaries_without_retaining_one_fragment_per_line():
    source = """这是第一句话
这是同一段的第二句话

这是新的一段
"""

    result = module.normalize_text(source)

    assert result == "这是第一句话 这是同一段的第二句话\n\n这是新的一段"
