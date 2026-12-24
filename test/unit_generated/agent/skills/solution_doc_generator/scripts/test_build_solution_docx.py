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

MODULE_PATH = "src.agent.skills.solution-doc-generator.scripts.build_solution_docx"
SOURCE_FILE = "src/agent/skills/solution-doc-generator/scripts/build_solution_docx.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['set_default_font', 'add_title', 'add_image_block', 'add_summary', 'add_sections', 'add_milestones', 'add_risks', 'add_next_actions', 'build_docx', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1}, {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_set_default_font() -> None:
    assert_function_snapshot(SOURCE_FILE, 'set_default_font', {'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_set_default_font() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_set_default_font() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_set_default_font() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_set_default_font() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'set_default_font', 'is_async': False, 'signature': '(document: Document) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_add_title() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_title', {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0002_add_title() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_add_title() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_add_title() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_add_title() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_title', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_add_image_block() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_image_block', {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0003_add_image_block() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_add_image_block() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_add_image_block() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_add_image_block() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_image_block', 'is_async': False, 'signature': '(document: Document, image: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_add_summary() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_summary', {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0004_add_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_add_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_add_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_add_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_summary', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_add_sections() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_sections', {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0005_add_sections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_add_sections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_add_sections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_add_sections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_sections', 'is_async': False, 'signature': '(document: Document, payload: dict, base_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_add_milestones() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_milestones', {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0006_add_milestones() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_add_milestones() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_add_milestones() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_add_milestones() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_milestones', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_add_risks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_risks', {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0007_add_risks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_add_risks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_add_risks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_add_risks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_risks', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_add_next_actions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'add_next_actions', {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1})


def test_behavior_positive_1__0008_add_next_actions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_add_next_actions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_add_next_actions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_add_next_actions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'add_next_actions', 'is_async': False, 'signature': '(document: Document, payload: dict) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_build_docx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'build_docx', {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_build_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_build_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_build_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_build_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'build_docx', 'is_async': False, 'signature': '(input_path: Path, output_path: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1})


def test_behavior_positive_1__0010_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)
