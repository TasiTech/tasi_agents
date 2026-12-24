import asyncio
import json
import os

import pytest

from src.agent.runtime import audit
from src.agent.sandbox.file_pages import list_page, read_page
from src.agent.vm import client
from src.agent.vm.tool_catalog import tools
from src.agent.vm.workspace_tools import InspectArtifactTool, SearchFilesTool
from test.test_agent_runtime import request, runtime


def test_server_catalog_matches_vm_selection(tmp_path):
    names = client.guest_config({"agent_class": "LoopAgent", "tools": ["ALL", "cron"]})["tools"]
    catalog = {tool.name: tool.parameters for tool in tools(tmp_path)}
    assert set(names) == catalog.keys()
    assert {"install_package", "search_files", "inspect_artifact", "apply_patch", "update_plan"} <= catalog.keys()
    assert "cron" not in catalog and "spawn_tool" not in catalog
    assert set(catalog["kb_search"]["properties"]) == {"query", "top_k", "kb_id"}
    config = client.guest_config({"agent_class": "LoopAgent", "tools": ["shell", "search_files"],
                                  "args": {"deferred_tools": ["search_files", "python", "cron", None]}})
    assert config["args"]["deferred_tools"] == ["search_files"]


def test_update_plan_emits_current_steps_and_rejects_parallel_active_steps(tmp_path):
    plan_tool, = tools(tmp_path, names=["update_plan"])
    plan = [{"step": "Read input", "status": "completed"}, {"step": "Write summary", "status": "in_progress"}]
    result = asyncio.run(plan_tool.execute(plan))
    assert result.content == "- [x] Read input\n- [~] Write summary"
    plan[0]["status"] = "in_progress"
    assert not asyncio.run(plan_tool.execute(plan)).success


def test_receipts_are_single_use_and_only_record_tool_outcomes(runtime, monkeypatch):
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    app = client.RemoteApp(request(), {"agent_class": "LoopAgent", "tools": ["python"]})
    for value in ("success", "failure", "timeout"):
        app._tool_receipts[value] = ("python", None)
        frame = {"type": "tool_status", "receipt": value, "status": value}
        app._tool_status(frame)
        with pytest.raises(ValueError, match="Unexpected"):
            app._tool_status(frame)
    with pytest.raises(ValueError, match="Invalid"):
        app._tool_status({"type": "tool_status", "receipt": "unknown", "status": "success", "payload": "private"})
    app._tool_receipts["untracked"] = ("python", None)
    with pytest.raises(ValueError, match="Invalid VM tool recovery signal"):
        app._tool_status({"type": "tool_status", "receipt": "untracked", "status": "success", "recovery": "process_completed"})
    audit.record("bob", "bob", "previous", "vm_tool_approved", "python")
    audit.record("bob", "bob", "previous", "vm_tool_blocked", "python")
    assert audit.tool_stats(runtime.store(), account="alice") == [
        {"name": "python", "succeeded": 1, "failed": 1, "timed_out": 1, "blocked": 0}]
    assert audit.tool_stats(runtime.store())[0]["blocked"] == 1


def test_text_and_directory_paging(tmp_path):
    source = tmp_path / "sample.txt"
    source.write_bytes(b"one\r\ntwo\r\nthree\r\n")
    content, truncated = read_page(source, 2, 1)
    assert content.startswith("two\n") and "start_line=3" in content and truncated
    assert read_page(source, 3, 1) == ("three\n", False)
    (tmp_path / "another.txt").touch()
    (tmp_path / "ignored.csv").touch()
    assert list_page(tmp_path, 1, 1, "*.txt") == ("📄 sample.txt", False)
    source.write_bytes(b"x" * 32769)
    with pytest.raises(ValueError, match="32 KiB"):
        read_page(source)


@pytest.mark.skipif(os.name != "posix", reason="The session worker runs inside a Linux guest")
def test_search_and_artifact_boundary(tmp_path):
    from docx import Document
    from openpyxl import Workbook
    from pptx import Presentation
    from pypdf import PdfWriter

    root = tmp_path / "work"
    root.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("needle secret", encoding="utf-8")
    (root / "alias.txt").symlink_to(outside)
    (root / "elsewhere").symlink_to(tmp_path, target_is_directory=True)
    os.link(outside, root / "hard.txt")
    (root / "notes.txt").write_text("one\nNeedle 42\nNeedle 43\n", encoding="utf-8")

    search = SearchFilesTool(root)
    result = asyncio.run(search.execute(r"needle \d+", mode="content", regex=True, limit=1))
    data = json.loads(result.content)
    assert data == {"matches": [{"path": "notes.txt", "line": 2, "text": "Needle 42"}], "truncated": True}
    assert not asyncio.run(search.execute("*", path="elsewhere")).success
    assert not asyncio.run(search.execute("*", path="../")).success

    document = Document()
    document.add_paragraph("Title")
    document.add_table(rows=1, cols=1)
    document.save(root / "report.docx")
    slides = Presentation()
    slides.slides.add_slide(slides.slide_layouts[0])
    slides.save(root / "slides.pptx")
    book = Workbook()
    book.active["A1"] = "=2+2"
    book.save(root / "budget.xlsx")
    pdf = PdfWriter()
    pdf.add_blank_page(width=300, height=300)
    pdf.write(root / "document.pdf")

    inspect = InspectArtifactTool(root)
    for name, field, expected in (("report.docx", "tables", 1), ("slides.pptx", "slides", 1),
                                  ("budget.xlsx", "formulas", 1), ("document.pdf", "pages", 1)):
        before = (root / name).read_bytes()
        result = asyncio.run(inspect.execute(name))
        assert result.success, result.error
        assert json.loads(result.content)[field] == expected
        assert (root / name).read_bytes() == before
    for path in ["alias.txt", "hard.txt", "elsewhere/outside.txt", "../outside.txt"]:
        assert not asyncio.run(inspect.execute(path)).success
