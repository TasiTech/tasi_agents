from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.agent.skills.solution-doc-generator.scripts.build_solution_pptx"
SOURCE_FILE = "src/agent/skills/solution-doc-generator/scripts/build_solution_pptx.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['set_background', 'add_header', 'add_bullets', 'add_image', 'add_cover', 'add_summary_slide', 'add_section_slide', 'add_milestones_slide', 'add_risks_slide', 'add_closing_slide', 'build_pptx', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1}, {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1}, {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_set_background() -> None:
    assert_function_snapshot(SOURCE_FILE, 'set_background', {'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_set_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_set_background() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_set_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_set_background() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_background', 'is_async': False, 'signature': '(slide) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_add_header() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_header', {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0002_add_header() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_add_header() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_add_header() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_add_header() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_header', 'is_async': False, 'signature': '(slide, title: str, subtitle: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_add_bullets() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_bullets', {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1})


def test_behavior_positive_1__0003_add_bullets() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_add_bullets() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_add_bullets() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_add_bullets() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_bullets', 'is_async': False, 'signature': '(slide, items: list[str], left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_add_image() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_image', {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_add_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_add_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_add_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_add_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image', 'is_async': False, 'signature': '(slide, image: dict, base_dir: Path, left: float, top: float, width: float, height: float) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_add_cover() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_cover', {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0005_add_cover() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_add_cover() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_add_cover() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_add_cover() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_cover', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_add_summary_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_summary_slide', {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0006_add_summary_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_add_summary_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_add_summary_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_add_summary_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_add_section_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_section_slide', {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0007_add_section_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_add_section_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_add_section_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_add_section_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_section_slide', 'is_async': False, 'signature': '(prs: Presentation, section: dict, project_name: str, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_add_milestones_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_milestones_slide', {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0008_add_milestones_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_add_milestones_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_add_milestones_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_add_milestones_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_add_risks_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_risks_slide', {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_add_risks_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_add_risks_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_add_risks_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_add_risks_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_add_closing_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_closing_slide', {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0010_add_closing_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_add_closing_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_add_closing_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_add_closing_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_closing_slide', 'is_async': False, 'signature': '(prs: Presentation, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_build_pptx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_pptx', {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0011_build_pptx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_build_pptx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_build_pptx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_build_pptx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_pptx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1})


def test_behavior_positive_1__0012_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)
