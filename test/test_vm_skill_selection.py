"""Skill selection and discovery across the sandbox boundary."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import tempfile

import pytest

from src.agent.tools import workspace_paths
from src.agent.vm import client, wire
from src.agent.vm.skill_mount import stage_skills
from test.test_agent_runtime import request, runtime


def _write_skill(folder, name, body="Read the instructions"):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Test instructions\n---\n{body}", encoding="utf-8"
    )


@pytest.fixture
def catalog(tmp_path, monkeypatch):
    root = tmp_path / "skills"
    monkeypatch.setattr(workspace_paths, "get_builtin_resource_path", lambda kind: root)
    return root


@pytest.mark.parametrize("kind", ["LoopAgent", "LiveAgent", "WorkflowAgent"])
def test_large_explicit_skill_selection_is_not_truncated(runtime, monkeypatch, catalog, kind):
    monkeypatch.setattr(client, "authorize", lambda user: None)
    names = [f"demo-{i:03}" for i in range(160)]
    for name in names + ["unused"]:
        _write_skill(catalog / name, name)
    config = {"agent_class": kind, "tools": ["read_file", "skills.demo-000",
              *[{"name": "skills." + name} for name in names]]}
    app = client.RemoteApp(request(), config)
    payload = wire.decode(wire.encode(app._payload()))
    assert set(payload["skills"]) == set(names)
    assert len(payload["config"]["tools"]) == len(names) + 1
    assert payload["config"]["tools"][0] == "read_file"
    assert "SKILL.md" in payload["skills"][names[-1]]


def test_nested_copy_uses_outer_skill_and_keeps_unrelated_collisions_blocked(catalog):
    _write_skill(catalog / "citation", "citation", "outer")
    _write_skill(catalog / "citation" / "citation", "citation", "inner")
    selection = {"skills": ["citation"]}
    assert client._skill_bundles(selection)["citation"]["SKILL.md"].endswith("outer")
    _write_skill(catalog / "other", "citation")
    with pytest.raises(ValueError, match="Conflicting"):
        client._skill_bundles(selection)


def test_limits_apply_to_files_and_bytes_not_skill_count(catalog):
    _write_skill(catalog / "example", "example", "a" * (512 * 1024))
    with pytest.raises(ValueError, match="package too large"):
        client._skill_bundles({"skills": ["example"]})


def test_office_skill_bundle_keeps_referenced_documents_scripts_and_schemas(monkeypatch):
    resource = Path(__file__).resolve().parents[1] / "resource" / "skills"
    monkeypatch.setattr(workspace_paths, "get_builtin_resource_path", lambda kind: resource)
    bundles = client._skill_bundles({"skills": ["docx", "pptx", "pdf", "xlsx"]})
    assert "docx-js.md" in bundles["docx"]
    assert "ooxml/scripts/unpack.py" in bundles["pptx"]
    assert any(path.endswith(".xsd") for path in bundles["pptx"])
    assert "forms.md" in bundles["pdf"]
    assert "recalc.py" in bundles["xlsx"]
    assert wire.decode(wire.encode({"skills": bundles}))["skills"].keys() == bundles.keys()


def test_workflow_node_manifest_equips_only_saved_node_selections(runtime, catalog, monkeypatch):
    monkeypatch.setattr(client, "authorize", lambda user: None)
    for name in ("writer", "reviewer", "unassigned"):
        _write_skill(catalog / name, name)
    app = client.RemoteApp(request(), {
        "agent_class": "WorkflowAgent", "tools": [], "workflow": {"nodes": {
            "draft": {"type": "agent", "tools": ["read_file"], "skills": ["writer"]},
            "check": {"type": "tool", "tool": "skills.reviewer"},
        }},
    })
    assert set(app.config["tools"]) == {"read_file", "writer", "reviewer"}
    assert app.skills.keys() == {"writer", "reviewer"}


def test_tool_search_cannot_be_shadowed_by_a_skill(catalog):
    _write_skill(catalog / "lookup", "tool_search")
    with pytest.raises(ValueError, match="Conflicting"):
        client._skill_bundles({"skills": ["tool_search"]})


@pytest.mark.parametrize("kind", ["LoopAgent", "LiveAgent", "WorkflowAgent"])
def test_only_selected_personal_skills_reach_the_current_users_worker(runtime, catalog, tmp_path, monkeypatch, kind):
    from src.agent.vm.worker import SessionTools

    monkeypatch.setattr(client, "authorize", lambda user: None)
    _write_skill(catalog / "common", "common", "builtin")
    _write_skill(catalog / "ops", "ops", "platform fallback")
    for owner in ("alice", "bob"):
        folder = tmp_path / "workspace" / owner / "skills" / "ops"
        _write_skill(folder, "ops", owner + " instructions")
        _write_skill(folder / "references" / "other", "nested", "not selected")
        _write_skill(folder.parent / "unused", "unused")
        (folder / "scripts").mkdir()
        (folder / "scripts" / "check.py").write_text(f"print('{owner}')")
        (folder / "references" / "tasks.json").write_text('{"task":"read"}')
        (folder / "library").mkdir()
        (folder / "library" / "validation.json").write_text('{"check":true}')
        (folder / "templates").mkdir()
        (folder / "templates/report.xlsx").write_bytes(b"PK\x03\x04\xff\x00")
        (folder / ".env").write_text("not part of the package")
    config = {"agent_class": kind, "tools": [{"name": "skills.ops"}, "skills.common"]}
    for owner in ("alice", "bob", "carol"):
        app = client.RemoteApp(request(user=owner), config)
        payload = wire.decode(wire.encode(app._payload()))
        assert set(payload["skills"]) == {"ops", "common"}
        files = payload["skills"]["ops"]
        assert payload["skills"]["common"]["SKILL.md"].endswith("builtin")
        if owner == "carol":
            assert list(files) == ["SKILL.md"] and files["SKILL.md"].endswith("platform fallback")
            continue
        assert set(files) == {"SKILL.md", "scripts/check.py", "references/tasks.json",
                              "library/validation.json", "templates/report.xlsx"}
        work = tmp_path / "guest" / owner / "workspace"
        work.mkdir(parents=True)
        # Simulate the supervisor bind without privileges. The namespace test
        # exercises a real read-only mount and both aliases.
        with stage_skills(work, payload["skills"]) as source:
            mounted = tmp_path / "view" / owner
            shutil.copytree(source, mounted / ".skills")
        monkeypatch.setenv("TASI_SKILLS_MOUNTED", "1")
        tools = SessionTools(mounted, owner, payload["config"]["tools"], payload["skills"])
        skill, = tools.get_tools(["skills.ops"])
        assert owner + " instructions" in asyncio.run(skill.execute()).content
        assert str(mounted / ".skills" / "ops") in asyncio.run(skill.execute()).content
        assert (mounted / ".skills/ops/templates/report.xlsx").read_bytes() == b"PK\x03\x04\xff\x00"
        assert f"print('{owner}')" in asyncio.run(skill.execute(ref_path="scripts/check.py")).content
    assert not client._skill_bundles({"skills": ["unused"]}, "carol")
    assert not client._skill_bundles({"skills": []}, "alice")


def test_workspace_skill_tools_scratch_and_artifact_filtering(runtime, tmp_path, monkeypatch):
    from src.agent.vm import bridge
    from src.agent.vm.transfer import GuestFiles
    from src.agent.vm.worker import SessionTools, _tool_scratch

    work = tmp_path / "workspace"
    work.mkdir()
    scratch = work / ".runtime-test"
    scratch.mkdir()
    monkeypatch.setenv("WORKSPACE_BASE_PATH", str(scratch))
    monkeypatch.setenv("TASI_VM_WORKER", "1")
    monkeypatch.setenv("TASI_SKILLS_MOUNTED", "1")
    monkeypatch.setattr(bridge, "channel", object())
    original_tmp = os.getenv("TMPDIR")
    skill = work / ".skills" / "ops"
    tools = ["ops", "list_dir", "read_file", "search_files", "write_file", "edit_file"]
    with GuestFiles(work) as files, _tool_scratch():
        files.snapshot()
        _write_skill(skill, "ops")
        (skill / "library").mkdir()
        (skill / "library/validation.json").write_text('{"rule":"validated"}')
        (work / ".deps").mkdir()
        (work / ".deps/local.py").write_text("value = 1")
        assert Path(tempfile.gettempdir()) == Path(os.environ["TMPDIR"]) == scratch / "tmp"
        (scratch / "tmp/test.txt").write_text("internal")
        session = SessionTools(work, "alice", tools, {"ops": {}})

        def call(name, **kwargs):
            tool, = session.get_tools([name])
            return asyncio.run(tool.execute(**kwargs))

        assert "SKILL.md" in call("list_dir", path=str(skill)).content
        assert "validated" in call("read_file", path=".skills/ops/library/validation.json").content
        search = call("search_files", path=str(skill), query="validated", mode="content")
        assert json.loads(search.content)["matches"][0]["path"] == ".skills/ops/library/validation.json"
        assert not call("search_files", path=".skills/../.deps", query="local").success
        assert not call("write_file", path=".skills/ops/test", content="change").success
        assert not call("edit_file", path=str(skill / "SKILL.md"), old_text="ops", new_text="other").success
        assert not call("read_file", path="../private.txt").success
        assert call("write_file", path="output.txt", content="ready").success
        assert [frame["relative_path"] for frame in files.outputs()] == ["output.txt"]
    assert os.getenv("TMPDIR") == original_tmp


def test_runc_skill_files_can_be_read_and_executed_in_the_workspace(runtime, tmp_path, monkeypatch):
    from src.agent.vm import bridge
    from src.agent.vm.worker import SessionTools

    work = tmp_path / "work"
    work.mkdir()
    private = tmp_path / "outside.txt"
    private.write_text("outside")
    monkeypatch.setenv("TASI_VM_WORKER", "1")
    monkeypatch.setenv("TASI_CONTAINER_RUNTIME", "runc")
    monkeypatch.setenv("TASI_SKILLS_MOUNTED", "1")
    monkeypatch.setattr(bridge, "channel", object())
    skills = {"weather-advisor": {
        "SKILL.md": "---\nname: weather-advisor\ndescription: Test forecast skill\n---\nRun `scripts/weather.py`.",
        "scripts/weather.py": "from pathlib import Path\n"
                              "print((Path(__file__).parent.parent / 'references/example.txt').read_text())\n",
        "references/example.txt": "forecast fixture",
    }}
    names = ["weather-advisor", "read_file", "write_file", "search_files", "python"]

    with stage_skills(work, skills, in_workspace=True) as directory:
        assert directory == work / ".skills" and not directory.is_symlink()
        script = directory / "weather-advisor/scripts/weather.py"
        assert script.stat().st_mode & 0o555 == 0o555 and not script.stat().st_mode & 0o222
        session = SessionTools(work, "alice", names, skills)

        def call(name, **kwargs):
            tool, = session.get_tools([name])
            return asyncio.run(tool.execute(**kwargs))

        description = call("weather-advisor")
        assert str(script) in description.content and ".tasi-skills-" not in description.content
        assert call("read_file", path=".skills/weather-advisor/scripts/weather.py").success
        assert call("read_file", path=str(script)).success
        search = call("search_files", path=".skills/weather-advisor", query="weather.py")
        assert json.loads(search.content)["matches"] == [{"path": ".skills/weather-advisor/scripts/weather.py"}]
        result = call("python", working_directory=".skills/weather-advisor",
                      code="import runpy; runpy.run_path('scripts/weather.py')")
        assert result.success and "forecast fixture" in result.content
        assert not call("read_file", path=str(private)).success
        assert not call("write_file", path=str(script), content="changed").success
        assert call("write_file", path="result.txt", content="result").success
    assert not directory.exists()
    assert (work / "result.txt").read_text() == "result"
    assert private.read_text() == "outside"


def test_staging_does_not_reuse_user_files_or_follow_links(tmp_path):
    work = tmp_path / "workspace"
    work.mkdir()
    _write_skill(work / ".skills" / "old", "old")
    with stage_skills(work, {"ops": {"SKILL.md": "selected"}}) as source:
        assert not (source / "old").exists()
        assert (source / "ops/SKILL.md").read_text() == "selected"
    assert not source.exists()
    with stage_skills(work, {}) as empty:
        assert not list(empty.iterdir())
    assert (work / ".skills/old/SKILL.md").is_file()
    for bad in ("../other", "/etc/passwd", "a/../../b", "a\\b", ".env"):
        with pytest.raises(ValueError):
            with stage_skills(work, {"ops": {"SKILL.md": "demo", bad: "bad"}}):
                pytest.fail("Invalid skill file was accepted")
    assert not list(tmp_path.glob(".tasi-skills-*"))
    linked = tmp_path / "linked"
    linked.mkdir()
    (linked / ".skills").symlink_to(work, target_is_directory=True)
    with pytest.raises(ValueError, match="mount point"):
        with stage_skills(linked, {"ops": {"SKILL.md": "test"}}):
            pytest.fail("Link was accepted")


def test_personal_skills_never_follow_foreign_links_or_use_paths_as_owners(runtime, catalog, tmp_path):
    from src.agent.tools.skills_manager import SkillsManager

    root = tmp_path / "workspace"
    secret = root / "bob/skills/private"
    _write_skill(secret, "private")
    local = root / "alice/skills"
    local.mkdir(parents=True)
    selection = {"skills": ["private"]}
    with pytest.raises(PermissionError):
        client._skill_bundles(selection, "../bob")
    (local / "foreign").symlink_to(secret, target_is_directory=True)
    (local / "SKILL.md").symlink_to(secret / "SKILL.md")
    _write_skill(catalog / "foreign", "builtin")
    (catalog / "foreign" / "guide.md").write_text("platform")
    workspace_paths.sync_user_resource_dir("alice", "skills")
    assert not (secret / "guide.md").exists()
    assert not SkillsManager._collect_skill_directories(local)
    assert not client._skill_bundles(selection, "alice")
    (local / "SKILL.md").unlink()
    os.link(secret / "SKILL.md", local / "SKILL.md")
    assert not SkillsManager._collect_skill_directories(local)
    assert not client._skill_bundles(selection, "alice")
    (root / "carol").symlink_to(root / "bob", target_is_directory=True)
    with pytest.raises(PermissionError):
        client._skill_bundles(selection, "carol")


@pytest.mark.parametrize("kind", ["LoopAgent", "LiveAgent", "WorkflowAgent"])
def test_only_runtime_search_gets_reviewed_alongside_assigned_skills(runtime, catalog, monkeypatch, kind):
    monkeypatch.setattr(client, "authorize", lambda user: None)
    _write_skill(catalog / "example", "example")
    app = client.RemoteApp(request(), {"agent_class": kind, "tools": ["skills.example"]})
    reviewed = []
    monkeypatch.setattr(client, "_review_tool", lambda agent, tool, *_: reviewed.append(tool.name))
    monkeypatch.setattr(client.usage, "metered_completion", lambda *a, **kw: [])
    monkeypatch.setattr(app, "_provider", lambda: None)
    monkeypatch.setattr(app, "_send", lambda msg: None)
    with pytest.raises(PermissionError):
        app._review("tool_search", {"query": "example"})
    app._model({"stream": True, "arguments": {"messages": [{"role": "user", "content": "find"}],
                 "tools": [{"type": "function", "function": {"name": name}}
                           for name in ["tool_search", "unassigned"]]}})
    app._review("tool_search", {"query": "example"})
    assert reviewed == ["tool_search"]
    with pytest.raises(PermissionError):
        app._review("unassigned", {})
    app._review("example", {})
    assert reviewed[-1] == "example"
