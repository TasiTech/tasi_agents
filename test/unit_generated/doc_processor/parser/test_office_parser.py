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

MODULE_PATH = "src.doc_processor.parser.office_parser"
SOURCE_FILE = "src/doc_processor/parser/office_parser.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['OfficeParser']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1}, {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1}, {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1}, {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1}, {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1}, {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_officeparser___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser.__init__', {'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1})


def test_behavior_positive_1__0001_officeparser___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_officeparser___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_officeparser___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_officeparser___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_officeparser_parse() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser.parse', {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0002_officeparser_parse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_officeparser_parse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_officeparser_parse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_officeparser_parse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser.parse', 'is_async': False, 'signature': '(self) -> tuple[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_officeparser__parse_xlsx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._parse_xlsx', {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_officeparser__parse_xlsx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_officeparser__parse_xlsx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_officeparser__parse_xlsx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_officeparser__parse_xlsx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_xlsx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_officeparser__save_image() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._save_image', {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1})


def test_behavior_positive_1__0004_officeparser__save_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_officeparser__save_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_officeparser__save_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_officeparser__save_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image', 'is_async': False, 'signature': '(self, image_bytes, image_name_prefix)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_officeparser__parse_docx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._parse_docx', {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_officeparser__parse_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_officeparser__parse_docx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_officeparser__parse_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_officeparser__parse_docx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_docx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_officeparser__table_to_markdown() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._table_to_markdown', {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_officeparser__table_to_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_officeparser__table_to_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_officeparser__table_to_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_officeparser__table_to_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._table_to_markdown', 'is_async': False, 'signature': '(self, table) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_officeparser__save_image_from_bytes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._save_image_from_bytes', {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1})


def test_behavior_positive_1__0007_officeparser__save_image_from_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_officeparser__save_image_from_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_officeparser__save_image_from_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_officeparser__save_image_from_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._save_image_from_bytes', 'is_async': False, 'signature': '(self, image_bytes, prefix)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_officeparser__parse_pptx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'OfficeParser._parse_pptx', {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0008_officeparser__parse_pptx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_officeparser__parse_pptx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_officeparser__parse_pptx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_officeparser__parse_pptx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'OfficeParser._parse_pptx', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)
