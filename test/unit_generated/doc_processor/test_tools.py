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

MODULE_PATH = "src.doc_processor.tools"
SOURCE_FILE = "src/doc_processor/tools.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['rmSpace', 'findMaxDt', 'findMaxTm', 'pil_image_to_base64', 'image_bytes_to_base64', 'clean_image_attributes', 'resize_image']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1}, {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1}, {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1}, {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1}, {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_rmspace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'rmSpace', {'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1})


def test_behavior_positive_1__0001_rmspace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_rmspace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_rmspace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_rmspace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'rmSpace', 'is_async': False, 'signature': '(txt)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_findmaxdt() -> None:
    assert_function_snapshot(SOURCE_FILE, 'findMaxDt', {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1})


def test_behavior_positive_1__0002_findmaxdt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_findmaxdt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_findmaxdt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_findmaxdt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxDt', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_findmaxtm() -> None:
    assert_function_snapshot(SOURCE_FILE, 'findMaxTm', {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1})


def test_behavior_positive_1__0003_findmaxtm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_findmaxtm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_findmaxtm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_findmaxtm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'findMaxTm', 'is_async': False, 'signature': '(fnm)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_pil_image_to_base64() -> None:
    assert_function_snapshot(SOURCE_FILE, 'pil_image_to_base64', {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_pil_image_to_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_pil_image_to_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_pil_image_to_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_pil_image_to_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'pil_image_to_base64', 'is_async': False, 'signature': '(img: Image.Image) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_image_bytes_to_base64() -> None:
    assert_function_snapshot(SOURCE_FILE, 'image_bytes_to_base64', {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_image_bytes_to_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_image_bytes_to_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_image_bytes_to_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_image_bytes_to_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'image_bytes_to_base64', 'is_async': False, 'signature': '(img) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_clean_image_attributes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'clean_image_attributes', {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1})


def test_behavior_positive_1__0007_clean_image_attributes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_clean_image_attributes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_clean_image_attributes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_clean_image_attributes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean_image_attributes', 'is_async': False, 'signature': '(md_data)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_resize_image() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resize_image', {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1})


def test_behavior_positive_1__0008_resize_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_resize_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_resize_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_resize_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resize_image', 'is_async': False, 'signature': '(input_path, bucket, resize_filename)', 'occurrence': 1}, variant=2)
