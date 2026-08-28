from pathlib import Path
import importlib.util
import subprocess


SCRIPT = Path(__file__).parents[1] / "scripts" / "verify_public_release.py"
spec = importlib.util.spec_from_file_location("verify_public_release", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def test_rejects_unexpected_media_and_project_memory_paths(tmp_path):
    (tmp_path / "README.md").write_text("safe", encoding="utf-8")
    (tmp_path / "private.mp3").write_bytes(b"audio")
    memory = tmp_path / ".project-memory"
    memory.mkdir()
    (memory / "facts.md").write_text("private", encoding="utf-8")

    findings = module.verify_tree(
        tmp_path,
        tracked_paths={"README.md", "private.mp3", ".project-memory/facts.md"},
        allowed_paths={"README.md"},
    )

    codes = {finding["code"] for finding in findings}
    assert {"unexpected_file", "forbidden_path"} <= codes


def test_rejects_personal_paths_query_urls_and_real_bvid(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(
        "/" + "Users" + "/alice/private "
        + "https://example.com/video" + "?token=secret "
        + "BV1xx" + "411c7mD",
        encoding="utf-8",
    )

    findings = module.verify_tree(
        tmp_path,
        tracked_paths={"README.md"},
        allowed_paths={"README.md"},
    )

    codes = {finding["code"] for finding in findings}
    assert {"personal_path", "query_url", "real_bvid"} <= codes


def test_accepts_documented_synthetic_fixture(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("Synthetic BV1AbC2dE3fG with no personal data.", encoding="utf-8")

    assert (
        module.verify_tree(
            tmp_path,
            tracked_paths={"README.md"},
            allowed_paths={"README.md"},
        )
        == []
    )


def test_git_verifier_reads_staged_blob_not_safe_worktree_copy(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    readme = tmp_path / "README.md"
    staged_private = "/" + "Users" + "/alice/private"
    readme.write_text(staged_private, encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=tmp_path, check=True)
    readme.write_text("safe working tree", encoding="utf-8")

    findings = module.verify_git_index(tmp_path, allowed_paths={"README.md"})

    assert any(finding["code"] == "personal_path" for finding in findings)
