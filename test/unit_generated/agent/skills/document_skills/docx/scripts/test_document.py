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

MODULE_PATH = "src.agent.skills.document-skills.docx.scripts.document"
SOURCE_FILE = "src/agent/skills/document-skills/docx/scripts/document.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DocxXMLEditor', '_generate_hex_id', '_generate_rsid', 'Document']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1}, {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1}, {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1}, {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1}, {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1}, {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1}, {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1}, {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1}, {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1}, {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1}, {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1}, {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1}, {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1}, {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1}, {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1}, {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1}, {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1}, {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_docxxmleditor___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.__init__', {'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1})


def test_behavior_positive_1__0001_docxxmleditor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_docxxmleditor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_docxxmleditor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_docxxmleditor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.__init__', 'is_async': False, 'signature': "(self, xml_path, rsid: str, author: str = 'Claude', initials: str = 'C')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_docxxmleditor__get_next_change_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor._get_next_change_id', {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_docxxmleditor__get_next_change_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_docxxmleditor__get_next_change_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_docxxmleditor__get_next_change_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_docxxmleditor__get_next_change_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._get_next_change_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_docxxmleditor__ensure_w16du_namespace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor._ensure_w16du_namespace', {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_docxxmleditor__ensure_w16du_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_docxxmleditor__ensure_w16du_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_docxxmleditor__ensure_w16du_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_docxxmleditor__ensure_w16du_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16du_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_docxxmleditor__ensure_w16cex_namespace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor._ensure_w16cex_namespace', {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_docxxmleditor__ensure_w16cex_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_docxxmleditor__ensure_w16cex_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_docxxmleditor__ensure_w16cex_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_docxxmleditor__ensure_w16cex_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w16cex_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_docxxmleditor__ensure_w14_namespace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor._ensure_w14_namespace', {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_docxxmleditor__ensure_w14_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_docxxmleditor__ensure_w14_namespace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_docxxmleditor__ensure_w14_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_docxxmleditor__ensure_w14_namespace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._ensure_w14_namespace', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_docxxmleditor__inject_attributes_to_nodes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor._inject_attributes_to_nodes', {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1})


def test_behavior_positive_1__0006_docxxmleditor__inject_attributes_to_nodes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_docxxmleditor__inject_attributes_to_nodes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_docxxmleditor__inject_attributes_to_nodes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_docxxmleditor__inject_attributes_to_nodes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor._inject_attributes_to_nodes', 'is_async': False, 'signature': '(self, nodes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_docxxmleditor_replace_node() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.replace_node', {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1})


def test_behavior_positive_1__0007_docxxmleditor_replace_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_docxxmleditor_replace_node() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_docxxmleditor_replace_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_docxxmleditor_replace_node() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.replace_node', 'is_async': False, 'signature': '(self, elem, new_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_docxxmleditor_insert_after() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.insert_after', {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0008_docxxmleditor_insert_after() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_docxxmleditor_insert_after() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_docxxmleditor_insert_after() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_docxxmleditor_insert_after() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_after', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_docxxmleditor_insert_before() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.insert_before', {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0009_docxxmleditor_insert_before() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_docxxmleditor_insert_before() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_docxxmleditor_insert_before() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_docxxmleditor_insert_before() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.insert_before', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_docxxmleditor_append_to() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.append_to', {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1})


def test_behavior_positive_1__0010_docxxmleditor_append_to() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_docxxmleditor_append_to() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_docxxmleditor_append_to() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_docxxmleditor_append_to() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.append_to', 'is_async': False, 'signature': '(self, elem, xml_content)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_docxxmleditor_revert_insertion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.revert_insertion', {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1})


def test_behavior_positive_1__0011_docxxmleditor_revert_insertion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_docxxmleditor_revert_insertion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_docxxmleditor_revert_insertion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_docxxmleditor_revert_insertion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_insertion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_docxxmleditor_revert_deletion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.revert_deletion', {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1})


def test_behavior_positive_1__0012_docxxmleditor_revert_deletion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_docxxmleditor_revert_deletion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_docxxmleditor_revert_deletion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_docxxmleditor_revert_deletion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.revert_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_docxxmleditor_suggest_paragraph() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.suggest_paragraph', {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_docxxmleditor_suggest_paragraph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_docxxmleditor_suggest_paragraph() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_docxxmleditor_suggest_paragraph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_docxxmleditor_suggest_paragraph() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_paragraph', 'is_async': False, 'signature': '(xml_content: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_docxxmleditor_suggest_deletion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocxXMLEditor.suggest_deletion', {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1})


def test_behavior_positive_1__0014_docxxmleditor_suggest_deletion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_docxxmleditor_suggest_deletion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_docxxmleditor_suggest_deletion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_docxxmleditor_suggest_deletion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocxXMLEditor.suggest_deletion', 'is_async': False, 'signature': '(self, elem)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_generate_hex_id() -> None:
    assert_function_snapshot(SOURCE_FILE, '_generate_hex_id', {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1})


def test_behavior_positive_1__0015_generate_hex_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_generate_hex_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_generate_hex_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_generate_hex_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_hex_id', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_generate_rsid() -> None:
    assert_function_snapshot(SOURCE_FILE, '_generate_rsid', {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1})


def test_behavior_positive_1__0016_generate_rsid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_generate_rsid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_generate_rsid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_generate_rsid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_generate_rsid', 'is_async': False, 'signature': '() -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_document___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.__init__', {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1})


def test_behavior_positive_1__0017_document___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_document___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_document___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_document___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__init__', 'is_async': False, 'signature': "(self, unpacked_dir, rsid = None, track_revisions = False, author = 'Claude', initials = 'C')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_document___getitem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.__getitem__', {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1})


def test_behavior_positive_1__0018_document___getitem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_document___getitem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_document___getitem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_document___getitem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__getitem__', 'is_async': False, 'signature': '(self, xml_path: str) -> DocxXMLEditor', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_document_add_comment() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.add_comment', {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0019_document_add_comment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_document_add_comment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_document_add_comment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_document_add_comment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.add_comment', 'is_async': False, 'signature': '(self, start, end, text: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_document_reply_to_comment() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.reply_to_comment', {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0020_document_reply_to_comment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_document_reply_to_comment() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_document_reply_to_comment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_document_reply_to_comment() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.reply_to_comment', 'is_async': False, 'signature': '(self, parent_comment_id: int, text: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_document___del() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.__del__', {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0021_document___del() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_document___del() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_document___del() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_document___del() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.__del__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_document_validate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.validate', {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0022_document_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_document_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_document_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_document_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.validate', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_document_save() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document.save', {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1})


def test_behavior_positive_1__0023_document_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_document_save() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_document_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_document_save() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document.save', 'is_async': False, 'signature': '(self, destination = None, validate = True) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_document__get_next_comment_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._get_next_comment_id', {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0024_document__get_next_comment_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_document__get_next_comment_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_document__get_next_comment_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_document__get_next_comment_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._get_next_comment_id', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_document__load_existing_comments() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._load_existing_comments', {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0025_document__load_existing_comments() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_document__load_existing_comments() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_document__load_existing_comments() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_document__load_existing_comments() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._load_existing_comments', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_document__setup_tracking() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._setup_tracking', {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1})


def test_behavior_positive_1__0026_document__setup_tracking() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_document__setup_tracking() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_document__setup_tracking() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_document__setup_tracking() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._setup_tracking', 'is_async': False, 'signature': '(self, track_revisions = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_document__update_people_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._update_people_xml', {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1})


def test_behavior_positive_1__0027_document__update_people_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_document__update_people_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_document__update_people_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_document__update_people_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_people_xml', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_document__add_content_type_for_people() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_content_type_for_people', {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1})


def test_behavior_positive_1__0028_document__add_content_type_for_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_document__add_content_type_for_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_document__add_content_type_for_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_document__add_content_type_for_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_content_type_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_document__add_relationship_for_people() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_relationship_for_people', {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1})


def test_behavior_positive_1__0029_document__add_relationship_for_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_document__add_relationship_for_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_document__add_relationship_for_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_document__add_relationship_for_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_relationship_for_people', 'is_async': False, 'signature': '(self, path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0030_document__update_settings() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._update_settings', {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1})


def test_behavior_positive_1__0030_document__update_settings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0030_document__update_settings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0030_document__update_settings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0030_document__update_settings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._update_settings', 'is_async': False, 'signature': '(self, path, track_revisions = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0031_document__add_to_comments_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_to_comments_xml', {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1})


def test_behavior_positive_1__0031_document__add_to_comments_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0031_document__add_to_comments_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0031_document__add_to_comments_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0031_document__add_to_comments_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_xml', 'is_async': False, 'signature': '(self, comment_id, para_id, text, author, initials, timestamp)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0032_document__add_to_comments_extended_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_to_comments_extended_xml', {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1})


def test_behavior_positive_1__0032_document__add_to_comments_extended_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0032_document__add_to_comments_extended_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0032_document__add_to_comments_extended_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0032_document__add_to_comments_extended_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extended_xml', 'is_async': False, 'signature': '(self, para_id, parent_para_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0033_document__add_to_comments_ids_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_to_comments_ids_xml', {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1})


def test_behavior_positive_1__0033_document__add_to_comments_ids_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0033_document__add_to_comments_ids_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0033_document__add_to_comments_ids_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0033_document__add_to_comments_ids_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_ids_xml', 'is_async': False, 'signature': '(self, para_id, durable_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0034_document__add_to_comments_extensible_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_to_comments_extensible_xml', {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1})


def test_behavior_positive_1__0034_document__add_to_comments_extensible_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0034_document__add_to_comments_extensible_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0034_document__add_to_comments_extensible_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0034_document__add_to_comments_extensible_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_to_comments_extensible_xml', 'is_async': False, 'signature': '(self, durable_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0035_document__comment_range_start_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._comment_range_start_xml', {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1})


def test_behavior_positive_1__0035_document__comment_range_start_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0035_document__comment_range_start_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0035_document__comment_range_start_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0035_document__comment_range_start_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_start_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0036_document__comment_range_end_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._comment_range_end_xml', {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1})


def test_behavior_positive_1__0036_document__comment_range_end_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0036_document__comment_range_end_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0036_document__comment_range_end_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0036_document__comment_range_end_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_range_end_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0037_document__comment_ref_run_xml() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._comment_ref_run_xml', {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1})


def test_behavior_positive_1__0037_document__comment_ref_run_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0037_document__comment_ref_run_xml() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0037_document__comment_ref_run_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0037_document__comment_ref_run_xml() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._comment_ref_run_xml', 'is_async': False, 'signature': '(self, comment_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0038_document__has_relationship() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._has_relationship', {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1})


def test_behavior_positive_1__0038_document__has_relationship() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0038_document__has_relationship() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0038_document__has_relationship() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0038_document__has_relationship() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_relationship', 'is_async': False, 'signature': '(self, editor, target)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0039_document__has_override() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._has_override', {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1})


def test_behavior_positive_1__0039_document__has_override() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0039_document__has_override() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0039_document__has_override() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0039_document__has_override() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_override', 'is_async': False, 'signature': '(self, editor, part_name)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0040_document__has_author() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._has_author', {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1})


def test_behavior_positive_1__0040_document__has_author() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0040_document__has_author() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0040_document__has_author() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0040_document__has_author() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._has_author', 'is_async': False, 'signature': '(self, editor, author)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0041_document__add_author_to_people() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._add_author_to_people', {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1})


def test_behavior_positive_1__0041_document__add_author_to_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0041_document__add_author_to_people() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0041_document__add_author_to_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0041_document__add_author_to_people() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._add_author_to_people', 'is_async': False, 'signature': '(self, author)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0042_document__ensure_comment_relationships() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._ensure_comment_relationships', {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0042_document__ensure_comment_relationships() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0042_document__ensure_comment_relationships() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0042_document__ensure_comment_relationships() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0042_document__ensure_comment_relationships() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_relationships', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0043_document__ensure_comment_content_types() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Document._ensure_comment_content_types', {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0043_document__ensure_comment_content_types() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0043_document__ensure_comment_content_types() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0043_document__ensure_comment_content_types() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0043_document__ensure_comment_content_types() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Document._ensure_comment_content_types', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
