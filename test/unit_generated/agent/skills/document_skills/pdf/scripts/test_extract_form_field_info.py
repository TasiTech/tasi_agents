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

MODULE_PATH = "src.agent.skills.document-skills.pdf.scripts.extract_form_field_info"
SOURCE_FILE = "src/agent/skills/document-skills/pdf/scripts/extract_form_field_info.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_full_annotation_field_id', 'make_field_dict', 'get_field_info', 'write_field_info']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1}, {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1}, {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1}, {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_full_annotation_field_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_full_annotation_field_id', {'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1})


def test_behavior_positive_1__0001_get_full_annotation_field_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_full_annotation_field_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_full_annotation_field_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_full_annotation_field_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_full_annotation_field_id', 'is_async': False, 'signature': '(annotation)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_make_field_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'make_field_dict', {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1})


def test_behavior_positive_1__0002_make_field_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_make_field_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_make_field_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_make_field_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'make_field_dict', 'is_async': False, 'signature': '(field, field_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_get_field_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_field_info', {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1})


def test_behavior_positive_1__0003_get_field_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_get_field_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_get_field_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_get_field_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_field_info', 'is_async': False, 'signature': '(reader: PdfReader)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_write_field_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'write_field_info', {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1})


def test_behavior_positive_1__0004_write_field_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_write_field_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_write_field_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_write_field_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'write_field_info', 'is_async': False, 'signature': '(pdf_path: str, json_output_path: str)', 'occurrence': 1}, variant=2)
