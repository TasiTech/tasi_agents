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

MODULE_PATH = "src.doc_processor.doc_processor"
SOURCE_FILE = "src/doc_processor/doc_processor.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DocProcessor', 'process_doc']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1}, {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1}, {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1}, {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_docprocessor___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocProcessor.__init__', {'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_docprocessor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_docprocessor___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_docprocessor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_docprocessor___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.__init__', 'is_async': False, 'signature': '(self, doc_name, doc_location, doc_store_mode, start_page = 0, end_page = 100000, callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_docprocessor__form_meta_data() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocProcessor._form_meta_data', {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1})


def test_behavior_positive_1__0002_docprocessor__form_meta_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_docprocessor__form_meta_data() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_docprocessor__form_meta_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_docprocessor__form_meta_data() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._form_meta_data', 'is_async': False, 'signature': '(self, chunk, md_path, images, images_dir)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_docprocessor__read_doc_to_local() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocProcessor._read_doc_to_local', {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_docprocessor__read_doc_to_local() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_docprocessor__read_doc_to_local() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_docprocessor__read_doc_to_local() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_docprocessor__read_doc_to_local() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._read_doc_to_local', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_docprocessor__upload_doc_to_s3() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocProcessor._upload_doc_to_s3', {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1})


def test_behavior_positive_1__0004_docprocessor__upload_doc_to_s3() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_docprocessor__upload_doc_to_s3() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_docprocessor__upload_doc_to_s3() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_docprocessor__upload_doc_to_s3() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor._upload_doc_to_s3', 'is_async': False, 'signature': '(self, md_path, images_dir)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_docprocessor_get_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DocProcessor.get_chunks', {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_docprocessor_get_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_docprocessor_get_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_docprocessor_get_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_docprocessor_get_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DocProcessor.get_chunks', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_process_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'process_doc', {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1})


def test_behavior_positive_1__0006_process_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_process_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_process_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_process_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'process_doc', 'is_async': False, 'signature': '(doc_id, doc_name, doc_store_mode, doc_location, callback, start_page = 0, end_page = 100000)', 'occurrence': 1}, variant=2)
