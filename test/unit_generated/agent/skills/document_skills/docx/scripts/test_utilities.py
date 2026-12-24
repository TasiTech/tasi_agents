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

MODULE_PATH = "src.agent.skills.document-skills.docx.scripts.utilities"
SOURCE_FILE = "src/agent/skills/document-skills/docx/scripts/utilities.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['XMLEditor', '_create_line_tracking_parser']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1}, {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1}, {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_xmleditor___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.__init__', {'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1})


def test_behavior_positive_1__0001_xmleditor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_xmleditor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_xmleditor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_xmleditor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.__init__', 'is_async': False, 'signature': '(self, xml_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_xmleditor_get_node() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.get_node', {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_xmleditor_get_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_xmleditor_get_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_xmleditor_get_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_xmleditor_get_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_node', 'is_async': False, 'signature': '(self, tag: str, attrs: Optional[dict[str, str]] = None, line_number: Optional[Union[int, range]] = None, contains: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_xmleditor__get_element_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor._get_element_text', {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1})


def test_behavior_positive_1__0003_xmleditor__get_element_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_xmleditor__get_element_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_xmleditor__get_element_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_xmleditor__get_element_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._get_element_text', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_xmleditor_replace_node() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.replace_node', {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1})


def test_behavior_positive_1__0004_xmleditor_replace_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_xmleditor_replace_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_xmleditor_replace_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_xmleditor_replace_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_xmleditor_insert_after() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.insert_after', {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0005_xmleditor_insert_after() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_xmleditor_insert_after() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_xmleditor_insert_after() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_xmleditor_insert_after() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_xmleditor_insert_before() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.insert_before', {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0006_xmleditor_insert_before() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_xmleditor_insert_before() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_xmleditor_insert_before() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_xmleditor_insert_before() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_xmleditor_append_to() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.append_to', {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0007_xmleditor_append_to() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_xmleditor_append_to() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_xmleditor_append_to() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_xmleditor_append_to() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_xmleditor_get_next_rid() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.get_next_rid', {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0008_xmleditor_get_next_rid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_xmleditor_get_next_rid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_xmleditor_get_next_rid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_xmleditor_get_next_rid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.get_next_rid', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_xmleditor_save() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor.save', {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_xmleditor_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_xmleditor_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_xmleditor_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_xmleditor_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor.save', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_xmleditor__parse_fragment() -> None:
    assert_function_snapshot(SOURCE_FILE, 'XMLEditor._parse_fragment', {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0010_xmleditor__parse_fragment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_xmleditor__parse_fragment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_xmleditor__parse_fragment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_xmleditor__parse_fragment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'XMLEditor._parse_fragment', 'is_async': False, 'signature': '(self, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_create_line_tracking_parser() -> None:
    assert_function_snapshot(SOURCE_FILE, '_create_line_tracking_parser', {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0011_create_line_tracking_parser() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_create_line_tracking_parser() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_create_line_tracking_parser() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_create_line_tracking_parser() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_line_tracking_parser', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
