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

MODULE_PATH = "src.agent.skills.document-skills.docx.ooxml.scripts.validation.pptx"
SOURCE_FILE = "src/agent/skills/document-skills/docx/ooxml/scripts/validation/pptx.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['PPTXSchemaValidator']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1}, {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_pptxschemavalidator_validate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator.validate', {'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_pptxschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_pptxschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_pptxschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_pptxschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_pptxschemavalidator_validate_uuid_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator.validate_uuid_ids', {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_pptxschemavalidator_validate_uuid_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_pptxschemavalidator_validate_uuid_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_pptxschemavalidator_validate_uuid_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_pptxschemavalidator_validate_uuid_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_uuid_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_pptxschemavalidator__looks_like_uuid() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator._looks_like_uuid', {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1})


def test_behavior_positive_1__0003_pptxschemavalidator__looks_like_uuid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_pptxschemavalidator__looks_like_uuid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_pptxschemavalidator__looks_like_uuid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_pptxschemavalidator__looks_like_uuid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator._looks_like_uuid', 'is_async': False, 'signature': '(self, value)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_pptxschemavalidator_validate_slide_layout_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator.validate_slide_layout_ids', {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_pptxschemavalidator_validate_slide_layout_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_pptxschemavalidator_validate_slide_layout_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_pptxschemavalidator_validate_slide_layout_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_pptxschemavalidator_validate_slide_layout_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_slide_layout_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_pptxschemavalidator_validate_no_duplicate_slide_layouts() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_pptxschemavalidator_validate_no_duplicate_slide_layouts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_pptxschemavalidator_validate_no_duplicate_slide_layouts() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_pptxschemavalidator_validate_no_duplicate_slide_layouts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_pptxschemavalidator_validate_no_duplicate_slide_layouts() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_no_duplicate_slide_layouts', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_pptxschemavalidator_validate_notes_slide_references() -> None:
    assert_function_snapshot(SOURCE_FILE, 'PPTXSchemaValidator.validate_notes_slide_references', {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_pptxschemavalidator_validate_notes_slide_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_pptxschemavalidator_validate_notes_slide_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_pptxschemavalidator_validate_notes_slide_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_pptxschemavalidator_validate_notes_slide_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'PPTXSchemaValidator.validate_notes_slide_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
