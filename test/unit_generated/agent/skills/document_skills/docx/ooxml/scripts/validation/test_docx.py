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

MODULE_PATH = "src.agent.skills.document-skills.docx.ooxml.scripts.validation.docx"
SOURCE_FILE = "src/agent/skills/document-skills/docx/ooxml/scripts/validation/docx.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DOCXSchemaValidator']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_docxschemavalidator_validate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.validate', {'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_docxschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_docxschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_docxschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_docxschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_docxschemavalidator_validate_whitespace_preservation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.validate_whitespace_preservation', {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_docxschemavalidator_validate_whitespace_preservation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_docxschemavalidator_validate_whitespace_preservation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_docxschemavalidator_validate_whitespace_preservation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_docxschemavalidator_validate_whitespace_preservation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_whitespace_preservation', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_docxschemavalidator_validate_deletions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.validate_deletions', {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_docxschemavalidator_validate_deletions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_docxschemavalidator_validate_deletions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_docxschemavalidator_validate_deletions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_docxschemavalidator_validate_deletions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_deletions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_docxschemavalidator_count_paragraphs_in_unpacked() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.count_paragraphs_in_unpacked', {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_docxschemavalidator_count_paragraphs_in_unpacked() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_docxschemavalidator_count_paragraphs_in_unpacked() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_docxschemavalidator_count_paragraphs_in_unpacked() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_docxschemavalidator_count_paragraphs_in_unpacked() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_unpacked', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_docxschemavalidator_count_paragraphs_in_original() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.count_paragraphs_in_original', {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_docxschemavalidator_count_paragraphs_in_original() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_docxschemavalidator_count_paragraphs_in_original() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_docxschemavalidator_count_paragraphs_in_original() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_docxschemavalidator_count_paragraphs_in_original() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.count_paragraphs_in_original', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_docxschemavalidator_validate_insertions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.validate_insertions', {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_docxschemavalidator_validate_insertions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_docxschemavalidator_validate_insertions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_docxschemavalidator_validate_insertions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_docxschemavalidator_validate_insertions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.validate_insertions', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_docxschemavalidator_compare_paragraph_counts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DOCXSchemaValidator.compare_paragraph_counts', {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_docxschemavalidator_compare_paragraph_counts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_docxschemavalidator_compare_paragraph_counts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_docxschemavalidator_compare_paragraph_counts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_docxschemavalidator_compare_paragraph_counts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DOCXSchemaValidator.compare_paragraph_counts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
