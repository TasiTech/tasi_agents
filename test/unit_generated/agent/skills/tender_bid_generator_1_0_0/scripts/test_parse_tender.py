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

MODULE_PATH = "src.agent.skills.tender-bid-generator-1.0.0.scripts.parse_tender"
SOURCE_FILE = "src/agent/skills/tender-bid-generator-1.0.0/scripts/parse_tender.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['parse_pdf', 'parse_docx', 'parse_txt', 'extract_info', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_parse_pdf() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_pdf', {'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1})


def test_behavior_positive_1__0001_parse_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_parse_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_parse_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_parse_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_pdf', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_parse_docx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_docx', {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1})


def test_behavior_positive_1__0002_parse_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_parse_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_parse_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_parse_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_docx', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_parse_txt() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_txt', {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1})


def test_behavior_positive_1__0003_parse_txt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_parse_txt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_parse_txt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_parse_txt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_txt', 'is_async': False, 'signature': '(file_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_extract_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_info', {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1})


def test_behavior_positive_1__0004_extract_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_extract_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_extract_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_extract_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_info', 'is_async': False, 'signature': '(text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0005_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
