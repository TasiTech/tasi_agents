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

MODULE_PATH = "src.agent.skills.document-skills.pptx.scripts.replace"
SOURCE_FILE = "src/agent/skills/document-skills/pptx/scripts/replace.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['clear_paragraph_bullets', 'apply_paragraph_properties', 'apply_font_properties', 'detect_frame_overflow', 'validate_replacements', 'check_duplicate_keys', 'apply_replacements', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1}, {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1}, {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1}, {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1}, {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1}, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_clear_paragraph_bullets() -> None:
    assert_function_snapshot(SOURCE_FILE, 'clear_paragraph_bullets', {'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1})


def test_behavior_positive_1__0001_clear_paragraph_bullets() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_clear_paragraph_bullets() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_clear_paragraph_bullets() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_clear_paragraph_bullets() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clear_paragraph_bullets', 'is_async': False, 'signature': '(paragraph)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_apply_paragraph_properties() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_paragraph_properties', {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0002_apply_paragraph_properties() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_apply_paragraph_properties() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_apply_paragraph_properties() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_apply_paragraph_properties() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_paragraph_properties', 'is_async': False, 'signature': '(paragraph, para_data: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_apply_font_properties() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_font_properties', {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0003_apply_font_properties() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_apply_font_properties() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_apply_font_properties() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_apply_font_properties() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_font_properties', 'is_async': False, 'signature': '(run, para_data: Dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_detect_frame_overflow() -> None:
    assert_function_snapshot(SOURCE_FILE, 'detect_frame_overflow', {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1})


def test_behavior_positive_1__0004_detect_frame_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_detect_frame_overflow() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_detect_frame_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_detect_frame_overflow() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect_frame_overflow', 'is_async': False, 'signature': '(inventory: InventoryData) -> Dict[str, Dict[str, float]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_validate_replacements() -> None:
    assert_function_snapshot(SOURCE_FILE, 'validate_replacements', {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0005_validate_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_validate_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_validate_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_validate_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_replacements', 'is_async': False, 'signature': '(inventory: InventoryData, replacements: Dict) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_check_duplicate_keys() -> None:
    assert_function_snapshot(SOURCE_FILE, 'check_duplicate_keys', {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1})


def test_behavior_positive_1__0006_check_duplicate_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_check_duplicate_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_check_duplicate_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_check_duplicate_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_duplicate_keys', 'is_async': False, 'signature': '(pairs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_apply_replacements() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_replacements', {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1})


def test_behavior_positive_1__0007_apply_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_apply_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_apply_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_apply_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(pptx_file: str, json_file: str, output_file: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
