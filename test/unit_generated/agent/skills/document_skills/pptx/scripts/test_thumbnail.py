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

MODULE_PATH = "src.agent.skills.document-skills.pptx.scripts.thumbnail"
SOURCE_FILE = "src/agent/skills/document-skills/pptx/scripts/thumbnail.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['main', 'create_hidden_slide_placeholder', 'get_placeholder_regions', 'convert_to_images', 'create_grids', 'create_grid']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1}, {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1}, {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1}, {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}]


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


def test_function_snapshot__0002_create_hidden_slide_placeholder() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_hidden_slide_placeholder', {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1})


def test_behavior_positive_1__0002_create_hidden_slide_placeholder() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_create_hidden_slide_placeholder() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_create_hidden_slide_placeholder() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_create_hidden_slide_placeholder() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_hidden_slide_placeholder', 'is_async': False, 'signature': '(size)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_get_placeholder_regions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_placeholder_regions', {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1})


def test_behavior_positive_1__0003_get_placeholder_regions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_get_placeholder_regions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_get_placeholder_regions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_get_placeholder_regions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_placeholder_regions', 'is_async': False, 'signature': '(pptx_path)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_convert_to_images() -> None:
    assert_function_snapshot(SOURCE_FILE, 'convert_to_images', {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1})


def test_behavior_positive_1__0004_convert_to_images() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_convert_to_images() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_convert_to_images() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_convert_to_images() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'convert_to_images', 'is_async': False, 'signature': '(pptx_path, temp_dir, dpi)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_create_grids() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_grids', {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1})


def test_behavior_positive_1__0005_create_grids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_create_grids() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_create_grids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_create_grids() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grids', 'is_async': False, 'signature': '(image_paths, cols, width, output_path, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_create_grid() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_grid', {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1})


def test_behavior_positive_1__0006_create_grid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_create_grid() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_create_grid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_create_grid() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_grid', 'is_async': False, 'signature': '(image_paths, cols, width, start_slide_num = 0, placeholder_regions = None, slide_dimensions = None)', 'occurrence': 1}, variant=2)
