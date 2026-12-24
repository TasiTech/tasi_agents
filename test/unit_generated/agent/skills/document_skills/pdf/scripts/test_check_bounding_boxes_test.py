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

MODULE_PATH = "src.agent.skills.document-skills.pdf.scripts.check_bounding_boxes_test"
SOURCE_FILE = "src/agent/skills/document-skills/pdf/scripts/check_bounding_boxes_test.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['TestGetBoundingBoxMessages']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_testgetboundingboxmessages_create_json_stream() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.create_json_stream', {'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1})


def test_behavior_positive_1__0001_testgetboundingboxmessages_create_json_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_testgetboundingboxmessages_create_json_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_testgetboundingboxmessages_create_json_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_testgetboundingboxmessages_create_json_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.create_json_stream', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_testgetboundingboxmessages_test_no_intersections() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_no_intersections', {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_testgetboundingboxmessages_test_no_intersections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_testgetboundingboxmessages_test_no_intersections() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_testgetboundingboxmessages_test_no_intersections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_testgetboundingboxmessages_test_no_intersections() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_intersections', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_testgetboundingboxmessages_test_label_entry_intersection_same_field() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_testgetboundingboxmessages_test_label_entry_intersection_same_field() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_testgetboundingboxmessages_test_label_entry_intersection_same_field() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_testgetboundingboxmessages_test_label_entry_intersection_same_field() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_testgetboundingboxmessages_test_label_entry_intersection_same_field() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_label_entry_intersection_same_field', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_testgetboundingboxmessages_test_intersection_between_different_fields() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_testgetboundingboxmessages_test_intersection_between_different_fields() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_testgetboundingboxmessages_test_intersection_between_different_fields() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_testgetboundingboxmessages_test_intersection_between_different_fields() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_testgetboundingboxmessages_test_intersection_between_different_fields() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_intersection_between_different_fields', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_testgetboundingboxmessages_test_different_pages_no_intersection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_testgetboundingboxmessages_test_different_pages_no_intersection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_testgetboundingboxmessages_test_different_pages_no_intersection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_testgetboundingboxmessages_test_different_pages_no_intersection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_testgetboundingboxmessages_test_different_pages_no_intersection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_different_pages_no_intersection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_testgetboundingboxmessages_test_entry_height_too_small() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_entry_height_too_small', {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_testgetboundingboxmessages_test_entry_height_too_small() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_testgetboundingboxmessages_test_entry_height_too_small() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_testgetboundingboxmessages_test_entry_height_too_small() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_testgetboundingboxmessages_test_entry_height_too_small() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_too_small', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_testgetboundingboxmessages_test_entry_height_adequate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_entry_height_adequate', {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0007_testgetboundingboxmessages_test_entry_height_adequate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_testgetboundingboxmessages_test_entry_height_adequate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_testgetboundingboxmessages_test_entry_height_adequate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_testgetboundingboxmessages_test_entry_height_adequate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_entry_height_adequate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_testgetboundingboxmessages_test_default_font_size() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_default_font_size', {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0008_testgetboundingboxmessages_test_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_testgetboundingboxmessages_test_default_font_size() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_testgetboundingboxmessages_test_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_testgetboundingboxmessages_test_default_font_size() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_default_font_size', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_testgetboundingboxmessages_test_no_entry_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_no_entry_text', {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_testgetboundingboxmessages_test_no_entry_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_testgetboundingboxmessages_test_no_entry_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_testgetboundingboxmessages_test_no_entry_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_testgetboundingboxmessages_test_no_entry_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_no_entry_text', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_testgetboundingboxmessages_test_multiple_errors_limit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_multiple_errors_limit', {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_testgetboundingboxmessages_test_multiple_errors_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_testgetboundingboxmessages_test_multiple_errors_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_testgetboundingboxmessages_test_multiple_errors_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_testgetboundingboxmessages_test_multiple_errors_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_multiple_errors_limit', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_testgetboundingboxmessages_test_edge_touching_boxes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TestGetBoundingBoxMessages.test_edge_touching_boxes', {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_testgetboundingboxmessages_test_edge_touching_boxes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_testgetboundingboxmessages_test_edge_touching_boxes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_testgetboundingboxmessages_test_edge_touching_boxes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_testgetboundingboxmessages_test_edge_touching_boxes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TestGetBoundingBoxMessages.test_edge_touching_boxes', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
