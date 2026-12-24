from src.agent.tools.skill_tool import SkillTool


def test_skill_tool_loads_frontmatter_with_utf8_bom(tmp_path):
    skill_dir = tmp_path / "bom-skill"
    skill_dir.mkdir()
    skill_md = skill_dir / "SKILL.md"
    skill_md.write_text(
        "---\n"
        "name: bom-skill\n"
        "description: Skill file saved with UTF-8 BOM.\n"
        "---\n"
        "\n"
        "# BOM Skill\n"
        "\n"
        "Body text.\n",
        encoding="utf-8-sig",
    )

    skill = SkillTool.from_directory(skill_dir)

    assert skill.name == "bom-skill"
    assert skill.description == "Skill file saved with UTF-8 BOM."
    assert "Body text." in skill.content
