from pathlib import Path
import asyncio

from src.agent.tools.skills_manager import SkillsManager
from src.agent.tools.skill_tool import SkillTool


def _write_skill(skill_dir: Path, name: str) -> None:
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(
        f"""---
name: {name}
description: {name} description
---

Use this skill.
""",
        encoding="utf-8",
    )


def test_skills_manager_loads_skills_from_nested_category_directories(tmp_path: Path) -> None:
    _write_skill(tmp_path / "finance" / "market" / "quote", "quote-skill")

    manager = object.__new__(SkillsManager)
    manager.workspace_skills_path = tmp_path
    manager.default_skills_path = tmp_path
    manager.skill_roots = [tmp_path]

    skills = manager._load_skills_from_root(tmp_path)
    manager.skill_tools = skills

    assert [skill.name for skill in skills] == ["quote-skill"]

    details = manager.get_skills_details()
    assert details["quote-skill"]["category"] == "finance/market"


def test_old_workspace_only_lists_outer_citation_manager(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    builtin = tmp_path / "builtin"
    package = Path("docs/academic/citation-manager")
    _write_skill(builtin / package, "citation-manager")
    _write_skill(workspace / package, "citation-manager")
    _write_skill(workspace / package / "citation-manager", "citation-manager")
    _write_skill(workspace / package / "related", "related")
    manager = object.__new__(SkillsManager)
    manager.workspace_skills_path = workspace
    manager.default_skills_path = builtin
    manager.skill_roots = [workspace, builtin]
    manager.skill_tools = manager.load_skills()
    assert manager.get_skill_display_names() == ["citation-manager", "related"]
    details = manager.get_skills_details()["citation-manager"]
    assert Path(details["skill_dir"]) == (workspace / package).resolve()
    assert details["tool_name"] == "citation-manager"
    assert len(manager.get_skills(["citation-manager"])) == 1
    assert (workspace / package / "citation-manager" / "SKILL.md").is_file()


def test_skill_catalog_lists_builtin_and_personal_manifests_without_provisioning(tmp_path, monkeypatch) -> None:
    from src.agent.tools import skills_manager, workspace_paths
    from src.api.sys_api import agent_api

    builtin = tmp_path / "builtin"
    workspace = tmp_path / "workspace"
    alice = workspace / "alice" / "skills"
    _write_skill(builtin / "shared", "shared")
    _write_skill(alice / "personal", "personal")
    monkeypatch.setattr(skills_manager, "get_builtin_resource_path", lambda *_: builtin)
    monkeypatch.setattr(workspace_paths, "get_workspace_base_path", lambda: workspace)
    time = 100.0
    monkeypatch.setattr(agent_api, "monotonic", lambda: time)

    alice_catalog = asyncio.run(agent_api.get_skills_api("alice"))
    bob_catalog = asyncio.run(agent_api.get_skills_api("bob"))

    assert alice_catalog.skills == ["personal", "shared"]
    assert alice_catalog.skill_details["personal"]["source"] == "workspace"
    assert "Use this skill." in alice_catalog.skill_details["personal"]["skill_md"]
    assert alice_catalog.skill_details["shared"]["source"] == "builtin"
    assert bob_catalog.skills == ["shared"]
    assert not (alice / "shared").exists()
    assert not (workspace / "bob").exists()

    _write_skill(alice / "new", "new")
    assert asyncio.run(agent_api.get_skills_api("alice")).skills == alice_catalog.skills
    time += agent_api._SKILL_CATALOG_TTL
    assert asyncio.run(agent_api.get_skills_api("alice")).skills == ["new", "personal", "shared"]


def test_bundled_citation_manager_has_one_manifest() -> None:
    package = Path(__file__).resolve().parents[1] / "resource/skills/docs/academic/citation-manager"
    assert list(package.rglob("SKILL.md")) == [package / "SKILL.md"]
    assert SkillTool.from_directory(package).name == "citation-manager"


def test_kling_image_and_video_skills_are_independently_selectable(monkeypatch) -> None:
    from src.agent.vm import client

    media = Path(__file__).resolve().parents[1] / "resource/skills/media"
    manager = object.__new__(SkillsManager)
    manager.workspace_skills_path = None
    manager.default_skills_path = media
    manager.skill_roots = [media]
    manager.skill_tools = manager.load_skills()
    details = manager.get_skills_details()
    assert details["ImageGen"]["tool_name"] == "imagegen"
    assert details["VideoGen"]["tool_name"] == "videogen"
    assert details["kling-media"]["tool_name"] == "kling-media"
    monkeypatch.setattr(client, "_skill_sources", lambda user_id: [(media, media)])
    for name, title in (("imagegen", "ImageGen"), ("videogen", "VideoGen")):
        bundles = client._skill_bundles({"skills": [details[title]["tool_name"]]})
        assert set(bundles) == {name}
        assert f"# {title}" in bundles[name]["SKILL.md"]


def test_skill_tool_can_read_skill_relative_supporting_file(tmp_path: Path) -> None:
    _write_skill(tmp_path / "docs" / "writer", "writer-skill")
    reference = tmp_path / "docs" / "writer" / "references" / "guide.md"
    reference.parent.mkdir(parents=True, exist_ok=True)
    reference.write_text("Use the provider guide.", encoding="utf-8")

    tool = SkillTool.from_directory(tmp_path / "docs" / "writer")
    result = asyncio.run(tool.execute(ref_path="references/guide.md"))

    assert result.success is True
    assert "Use the provider guide." in (result.content or "")
    assert "references/guide.md" in (result.content or "")


def test_skill_tool_rejects_supporting_file_path_escape(tmp_path: Path) -> None:
    _write_skill(tmp_path / "docs" / "writer", "writer-skill")

    tool = SkillTool.from_directory(tmp_path / "docs" / "writer")
    result = asyncio.run(tool.execute(ref_path="../outside.md"))

    assert result.success is False
    assert "outside the skill root" in (result.error or "")
