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

MODULE_PATH = "src.agent.skills.citation-manager.scripts.citation_manager_tool"
SOURCE_FILE = "src/agent/skills/citation-manager/scripts/citation_manager_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ensure_data_dir', 'load_data', 'save_data', 'import_ref', 'format', 'bibliography', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1}, {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_ensure_data_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ensure_data_dir', {'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0001_ensure_data_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_ensure_data_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_ensure_data_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_ensure_data_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ensure_data_dir', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_load_data() -> None:
    assert_function_snapshot(SOURCE_FILE, 'load_data', {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0002_load_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_load_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_load_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_load_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_data', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_save_data() -> None:
    assert_function_snapshot(SOURCE_FILE, 'save_data', {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1})


def test_behavior_positive_1__0003_save_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_save_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_save_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_save_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'save_data', 'is_async': False, 'signature': '(data)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_import_ref() -> None:
    assert_function_snapshot(SOURCE_FILE, 'import_ref', {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1})


def test_behavior_positive_1__0004_import_ref() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_import_ref() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_import_ref() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_import_ref() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'import_ref', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_format() -> None:
    assert_function_snapshot(SOURCE_FILE, 'format', {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1})


def test_behavior_positive_1__0005_format() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_format() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_format() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_format() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'format', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_bibliography() -> None:
    assert_function_snapshot(SOURCE_FILE, 'bibliography', {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1})


def test_behavior_positive_1__0006_bibliography() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_bibliography() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_bibliography() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_bibliography() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'bibliography', 'is_async': False, 'signature': '(args)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0007_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
