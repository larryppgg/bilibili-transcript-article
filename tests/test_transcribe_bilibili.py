from pathlib import Path
import importlib.util

import pytest


SCRIPT = Path(__file__).parents[1] / "scripts" / "transcribe_bilibili.py"
spec = importlib.util.spec_from_file_location("transcribe_bilibili", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def test_extracts_bvid_from_full_url():
    assert (
        module.bvid_from("https://www.bilibili.com/video/BV1AbC2dE3fG/")
        == "BV1AbC2dE3fG"
    )


def test_rejects_source_without_bvid():
    with pytest.raises(ValueError):
        module.bvid_from("https://www.bilibili.com/")


def test_canonicalizes_bilibili_url_and_strips_tracking_query():
    tracking_query = "?spm_id" + "_from=333&vd" + "_source=private"
    bvid, url = module.canonical_source(
        "https://www.bilibili.com/video/BV1AbC2dE3fG/" + tracking_query
    )

    assert bvid == "BV1AbC2dE3fG"
    assert url == "https://www.bilibili.com/video/BV1AbC2dE3fG/"


def test_preserves_only_safe_multipart_selector():
    bvid, url = module.canonical_source(
        "https://www.bilibili.com/video/BV1AbC2dE3fG/"
        + "?p=2&from=tracking"
    )

    assert bvid == "BV1AbC2dE3fG"
    assert url == "https://www.bilibili.com/video/BV1AbC2dE3fG/" + "?p=2"


@pytest.mark.parametrize(
    "source",
    [
        "http://www.bilibili.com/video/BV1AbC2dE3fG/",
        "https://evil.example/video/BV1AbC2dE3fG/",
        "https://www.bilibili.com.evil.example/video/BV1AbC2dE3fG/",
        "https://user@www.bilibili.com/video/BV1AbC2dE3fG/",
        "https://www.bilibili.com:8443/video/BV1AbC2dE3fG/",
        "https://www.bilibili.com/search" + "?q=BV1AbC2dE3fG",
        "https://www.bilibili.com/video/BV1AbC2dE3fG/" + "?p=zero",
        "--config-location=BV1AbC2dE3fG",
    ],
)
def test_rejects_noncanonical_or_non_bilibili_sources(source):
    with pytest.raises(ValueError):
        module.canonical_source(source)


def test_download_command_terminates_options_and_uses_only_canonical_url(tmp_path):
    command = module.download_command(
        canonical_url="https://www.bilibili.com/video/BV1AbC2dE3fG/",
        browser="chrome",
        output_template=tmp_path / "BV1AbC2dE3fG.%(ext)s",
    )

    assert command[-2:] == ["--", "https://www.bilibili.com/video/BV1AbC2dE3fG/"]


def test_creates_private_output_directory_when_not_supplied():
    output_dir = module.prepare_output_dir(None, "BV1AbC2dE3fG")
    try:
        assert output_dir.is_dir()
        assert output_dir.stat().st_mode & 0o077 == 0
    finally:
        output_dir.rmdir()


def test_rejects_symlinked_or_preexisting_output_directory(tmp_path):
    public_dir = tmp_path / "public"
    public_dir.mkdir(mode=0o755)
    link = tmp_path / "link"
    link.symlink_to(public_dir, target_is_directory=True)

    with pytest.raises(ValueError, match="symlink"):
        module.prepare_output_dir(link, "BV1AbC2dE3fG")
    with pytest.raises(FileExistsError, match="must not already exist"):
        module.prepare_output_dir(public_dir, "BV1AbC2dE3fG")


def test_private_writer_refuses_existing_file_and_uses_mode_0600(tmp_path):
    target = tmp_path / "result.txt"
    module.write_private_text(target, "safe")

    assert target.read_text(encoding="utf-8") == "safe"
    assert target.stat().st_mode & 0o077 == 0
    with pytest.raises(FileExistsError):
        module.write_private_text(target, "overwrite")
