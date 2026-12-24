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

MODULE_PATH = "src.agent.skills.document-skills.docx.ooxml.scripts.pack"
SOURCE_FILE = "src/agent/skills/document-skills/docx/ooxml/scripts/pack.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['main', 'pack_document', 'validate_document', 'condense_xml']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1}, {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1}, {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1}]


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


def test_function_snapshot__0002_pack_document() -> None:
    assert_function_snapshot(SOURCE_FILE, 'pack_document', {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1})


def test_behavior_positive_1__0002_pack_document() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_pack_document() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_pack_document() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_pack_document() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'pack_document', 'is_async': False, 'signature': '(input_dir, output_file, validate = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_validate_document() -> None:
    assert_function_snapshot(SOURCE_FILE, 'validate_document', {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1})


def test_behavior_positive_1__0003_validate_document() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_validate_document() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_validate_document() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_validate_document() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'validate_document', 'is_async': False, 'signature': '(doc_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_condense_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'condense_xml', {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1})


def test_behavior_positive_1__0004_condense_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_condense_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_condense_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_condense_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'condense_xml', 'is_async': False, 'signature': '(xml_file)', 'occurrence': 1}, variant=2)
