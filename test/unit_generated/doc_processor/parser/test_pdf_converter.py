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

MODULE_PATH = "src.doc_processor.parser.pdf_converter"
SOURCE_FILE = "src/doc_processor/parser/pdf_converter.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['OfficeConverter', 'test_conversion']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1}, {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_officeconverter___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter.__init__', {'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1})


def test_behavior_positive_1__0001_officeconverter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_officeconverter___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_officeconverter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_officeconverter___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.__init__', 'is_async': False, 'signature': '(self, file_path: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_officeconverter_convert_to_pdf() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter.convert_to_pdf', {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_officeconverter_convert_to_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_officeconverter_convert_to_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_officeconverter_convert_to_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_officeconverter_convert_to_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter.convert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_officeconverter__convert_windows() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._convert_windows', {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_officeconverter__convert_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_officeconverter__convert_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_officeconverter__convert_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_officeconverter__convert_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_windows', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_officeconverter__convert_word_windows() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._convert_word_windows', {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1})


def test_behavior_positive_1__0004_officeconverter__convert_word_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_officeconverter__convert_word_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_officeconverter__convert_word_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_officeconverter__convert_word_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_word_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_officeconverter__convert_excel_windows() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._convert_excel_windows', {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1})


def test_behavior_positive_1__0005_officeconverter__convert_excel_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_officeconverter__convert_excel_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_officeconverter__convert_excel_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_officeconverter__convert_excel_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_excel_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_officeconverter__convert_ppt_windows() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._convert_ppt_windows', {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1})


def test_behavior_positive_1__0006_officeconverter__convert_ppt_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_officeconverter__convert_ppt_windows() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_officeconverter__convert_ppt_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_officeconverter__convert_ppt_windows() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_ppt_windows', 'is_async': False, 'signature': '(self, file_path, pdf_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_officeconverter__get_libreoffice_command() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._get_libreoffice_command', {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_officeconverter__get_libreoffice_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_officeconverter__get_libreoffice_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_officeconverter__get_libreoffice_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_officeconverter__get_libreoffice_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._get_libreoffice_command', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_officeconverter__convert_libreoffice() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeConverter._convert_libreoffice', {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0008_officeconverter__convert_libreoffice() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_officeconverter__convert_libreoffice() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_officeconverter__convert_libreoffice() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_officeconverter__convert_libreoffice() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeConverter._convert_libreoffice', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_test_conversion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'test_conversion', {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0009_test_conversion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_test_conversion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_test_conversion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_test_conversion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'test_conversion', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
