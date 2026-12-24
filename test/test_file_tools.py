import asyncio

import pytest

from src.agent.tools.file_tools import ApplyPatchTool, ReadFileTool

pytestmark = pytest.mark.usefixtures("development_tools")


def test_read_file_tool_rejects_non_utf8_text_with_actionable_error(tmp_path) -> None:
    source = tmp_path / "sample.docx"
    source.write_bytes(b"PK\x03\x04\x87\x00binary")

    result = asyncio.run(ReadFileTool(workspace=tmp_path).execute("sample.docx"))

    assert result.success is False
    assert result.content is None
    assert "not UTF-8 text" in (result.error or "")
    assert "document_parse" in (result.error or "")


def test_patch_validates_all_exact_hunks_before_replacing_file(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    original = b"header\r\nvalue=1\r\nfooter\r\n"
    source = work / "settings.txt"
    source.write_bytes(original)
    tool = ApplyPatchTool(workspace=work)
    patch = ("*** Begin Patch\n*** Update File: settings.txt\n@@\n header\n-value=1\n+value=2\n"
             "@@\n-footer\n+end\n*** End of File\n*** End Patch")
    assert not asyncio.run(tool.execute(patch.replace("-footer", "-missing"))).success
    assert source.read_bytes() == original
    source.write_bytes(original * 2)
    assert not asyncio.run(tool.execute(patch)).success
    assert source.read_bytes() == original * 2
    source.write_bytes(original)
    assert not asyncio.run(tool.execute(patch.replace("settings.txt", "../other.txt"))).success
    assert asyncio.run(tool.execute(patch)).success
    assert source.read_bytes() == b"header\r\nvalue=2\r\nend\r\n"
    assert not asyncio.run(tool.execute(patch)).success


def test_patch_cannot_edit_file_through_link_outside_workspace(tmp_path):
    outside = tmp_path / "private.txt"
    outside.write_text("keep", encoding="utf-8")
    work = tmp_path / "workspace"
    work.mkdir()
    try:
        (work / "alias.txt").symlink_to(outside)
    except OSError:
        pytest.skip("Host cannot create a symbolic link")
    patch = "*** Begin Patch\n*** Update File: alias.txt\n@@\n-keep\n+replace\n*** End Patch"
    assert not asyncio.run(ApplyPatchTool(workspace=work).execute(patch)).success
    assert outside.read_text(encoding="utf-8") == "keep"
