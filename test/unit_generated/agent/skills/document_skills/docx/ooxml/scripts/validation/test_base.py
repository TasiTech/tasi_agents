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

MODULE_PATH = "src.agent.skills.document-skills.docx.ooxml.scripts.validation.base"
SOURCE_FILE = "src/agent/skills/document-skills/docx/ooxml/scripts/validation/base.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseSchemaValidator']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_baseschemavalidator___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.__init__', {'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1})


def test_behavior_positive_1__0001_baseschemavalidator___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_baseschemavalidator___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_baseschemavalidator___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_baseschemavalidator___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_file, verbose = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_baseschemavalidator_validate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate', {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_baseschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_baseschemavalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_baseschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_baseschemavalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_baseschemavalidator_validate_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_xml', {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_baseschemavalidator_validate_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_baseschemavalidator_validate_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_baseschemavalidator_validate_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_baseschemavalidator_validate_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_xml', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_baseschemavalidator_validate_namespaces() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_namespaces', {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_baseschemavalidator_validate_namespaces() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_baseschemavalidator_validate_namespaces() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_baseschemavalidator_validate_namespaces() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_baseschemavalidator_validate_namespaces() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_namespaces', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_baseschemavalidator_validate_unique_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_unique_ids', {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_baseschemavalidator_validate_unique_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_baseschemavalidator_validate_unique_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_baseschemavalidator_validate_unique_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_baseschemavalidator_validate_unique_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_unique_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_baseschemavalidator_validate_file_references() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_file_references', {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_baseschemavalidator_validate_file_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_baseschemavalidator_validate_file_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_baseschemavalidator_validate_file_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_baseschemavalidator_validate_file_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_references', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_baseschemavalidator_validate_all_relationship_ids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_all_relationship_ids', {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_baseschemavalidator_validate_all_relationship_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_baseschemavalidator_validate_all_relationship_ids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_baseschemavalidator_validate_all_relationship_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_baseschemavalidator_validate_all_relationship_ids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_all_relationship_ids', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_baseschemavalidator__get_expected_relationship_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._get_expected_relationship_type', {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1})


def test_behavior_positive_1__0008_baseschemavalidator__get_expected_relationship_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_baseschemavalidator__get_expected_relationship_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_baseschemavalidator__get_expected_relationship_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_baseschemavalidator__get_expected_relationship_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_expected_relationship_type', 'is_async': False, 'signature': '(self, element_name)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_baseschemavalidator_validate_content_types() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_content_types', {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_baseschemavalidator_validate_content_types() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_baseschemavalidator_validate_content_types() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_baseschemavalidator_validate_content_types() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_baseschemavalidator_validate_content_types() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_baseschemavalidator_validate_file_against_xsd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_file_against_xsd', {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1})


def test_behavior_positive_1__0010_baseschemavalidator_validate_file_against_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_baseschemavalidator_validate_file_against_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_baseschemavalidator_validate_file_against_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_baseschemavalidator_validate_file_against_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_file_against_xsd', 'is_async': False, 'signature': '(self, xml_file, verbose = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_baseschemavalidator_validate_against_xsd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator.validate_against_xsd', {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_baseschemavalidator_validate_against_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_baseschemavalidator_validate_against_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_baseschemavalidator_validate_against_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_baseschemavalidator_validate_against_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator.validate_against_xsd', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_baseschemavalidator__get_schema_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._get_schema_path', {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1})


def test_behavior_positive_1__0012_baseschemavalidator__get_schema_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_baseschemavalidator__get_schema_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_baseschemavalidator__get_schema_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_baseschemavalidator__get_schema_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_schema_path', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_baseschemavalidator__clean_ignorable_namespaces() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._clean_ignorable_namespaces', {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1})


def test_behavior_positive_1__0013_baseschemavalidator__clean_ignorable_namespaces() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_baseschemavalidator__clean_ignorable_namespaces() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_baseschemavalidator__clean_ignorable_namespaces() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_baseschemavalidator__clean_ignorable_namespaces() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._clean_ignorable_namespaces', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_baseschemavalidator__remove_ignorable_elements() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._remove_ignorable_elements', {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1})


def test_behavior_positive_1__0014_baseschemavalidator__remove_ignorable_elements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_baseschemavalidator__remove_ignorable_elements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_baseschemavalidator__remove_ignorable_elements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_baseschemavalidator__remove_ignorable_elements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_ignorable_elements', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_baseschemavalidator__preprocess_for_mc_ignorable() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._preprocess_for_mc_ignorable', {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1})


def test_behavior_positive_1__0015_baseschemavalidator__preprocess_for_mc_ignorable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_baseschemavalidator__preprocess_for_mc_ignorable() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_baseschemavalidator__preprocess_for_mc_ignorable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_baseschemavalidator__preprocess_for_mc_ignorable() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._preprocess_for_mc_ignorable', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_baseschemavalidator__validate_single_file_xsd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._validate_single_file_xsd', {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1})


def test_behavior_positive_1__0016_baseschemavalidator__validate_single_file_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_baseschemavalidator__validate_single_file_xsd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_baseschemavalidator__validate_single_file_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_baseschemavalidator__validate_single_file_xsd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._validate_single_file_xsd', 'is_async': False, 'signature': '(self, xml_file, base_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_baseschemavalidator__get_original_file_errors() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._get_original_file_errors', {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1})


def test_behavior_positive_1__0017_baseschemavalidator__get_original_file_errors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_baseschemavalidator__get_original_file_errors() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_baseschemavalidator__get_original_file_errors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_baseschemavalidator__get_original_file_errors() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._get_original_file_errors', 'is_async': False, 'signature': '(self, xml_file)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_baseschemavalidator__remove_template_tags_from_text_nodes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseSchemaValidator._remove_template_tags_from_text_nodes', {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1})


def test_behavior_positive_1__0018_baseschemavalidator__remove_template_tags_from_text_nodes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_baseschemavalidator__remove_template_tags_from_text_nodes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_baseschemavalidator__remove_template_tags_from_text_nodes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_baseschemavalidator__remove_template_tags_from_text_nodes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseSchemaValidator._remove_template_tags_from_text_nodes', 'is_async': False, 'signature': '(self, xml_doc)', 'occurrence': 1}, variant=2)
