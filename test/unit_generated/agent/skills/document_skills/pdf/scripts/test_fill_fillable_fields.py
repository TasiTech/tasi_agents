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

MODULE_PATH = "src.agent.skills.document-skills.pdf.scripts.fill_fillable_fields"
SOURCE_FILE = "src/agent/skills/document-skills/pdf/scripts/fill_fillable_fields.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['fill_pdf_fields', 'validation_error_for_field_value', 'monkeypatch_pydpf_method']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1}, {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1}, {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_fill_pdf_fields() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fill_pdf_fields', {'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1})


def test_behavior_positive_1__0001_fill_pdf_fields() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_fill_pdf_fields() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_fill_pdf_fields() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_fill_pdf_fields() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_fields', 'is_async': False, 'signature': '(input_pdf_path: str, fields_json_path: str, output_pdf_path: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_validation_error_for_field_value() -> None:
    assert_function_snapshot(SOURCE_FILE, 'validation_error_for_field_value', {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1})


def test_behavior_positive_1__0002_validation_error_for_field_value() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_validation_error_for_field_value() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_validation_error_for_field_value() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_validation_error_for_field_value() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validation_error_for_field_value', 'is_async': False, 'signature': '(field_info, field_value)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_monkeypatch_pydpf_method() -> None:
    assert_function_snapshot(SOURCE_FILE, 'monkeypatch_pydpf_method', {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0003_monkeypatch_pydpf_method() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_monkeypatch_pydpf_method() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_monkeypatch_pydpf_method() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_monkeypatch_pydpf_method() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'monkeypatch_pydpf_method', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
