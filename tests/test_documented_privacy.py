from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_docs_disclose_remote_editorial_model_boundary():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")

    assert "音频和文本留在本机" not in readme
    assert "远程模型" in readme
    assert "editorial" in security.lower()
    assert "非本地模型" in skill
