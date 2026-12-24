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

MODULE_PATH = "src.agent.skills.document-skills.pdf.scripts.fill_pdf_form_with_annotations"
SOURCE_FILE = "src/agent/skills/document-skills/pdf/scripts/fill_pdf_form_with_annotations.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['transform_coordinates', 'fill_pdf_form']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1}, {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_transform_coordinates() -> None:
    assert_function_snapshot(SOURCE_FILE, 'transform_coordinates', {'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1})


def test_behavior_positive_1__0001_transform_coordinates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_transform_coordinates() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_transform_coordinates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_transform_coordinates() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform_coordinates', 'is_async': False, 'signature': '(bbox, image_width, image_height, pdf_width, pdf_height)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_fill_pdf_form() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fill_pdf_form', {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1})


def test_behavior_positive_1__0002_fill_pdf_form() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_fill_pdf_form() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_fill_pdf_form() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_fill_pdf_form() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fill_pdf_form', 'is_async': False, 'signature': '(input_pdf_path, fields_json_path, output_pdf_path)', 'occurrence': 1}, variant=2)
