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

MODULE_PATH = "src.agent.skills.document-skills.pptx.scripts.rearrange"
SOURCE_FILE = "src/agent/skills/document-skills/pptx/scripts/rearrange.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['main', 'duplicate_slide', 'delete_slide', 'reorder_slides', 'rearrange_presentation']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1}, {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0001_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_duplicate_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'duplicate_slide', {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1})


def test_behavior_positive_1__0002_duplicate_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_duplicate_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_duplicate_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_duplicate_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'duplicate_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_delete_slide() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_slide', {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1})


def test_behavior_positive_1__0003_delete_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_delete_slide() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_delete_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_delete_slide() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_slide', 'is_async': False, 'signature': '(pres, index)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_reorder_slides() -> None:
    assert_function_snapshot(SOURCE_FILE, 'reorder_slides', {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1})


def test_behavior_positive_1__0004_reorder_slides() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_reorder_slides() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_reorder_slides() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_reorder_slides() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'reorder_slides', 'is_async': False, 'signature': '(pres, slide_index, target_index)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_rearrange_presentation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'rearrange_presentation', {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1})


def test_behavior_positive_1__0005_rearrange_presentation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_rearrange_presentation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_rearrange_presentation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_rearrange_presentation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rearrange_presentation', 'is_async': False, 'signature': '(template_path, output_path, slide_sequence)', 'occurrence': 1}, variant=2)
