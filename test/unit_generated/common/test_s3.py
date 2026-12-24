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

MODULE_PATH = "src.common.s3"
SOURCE_FILE = "src/common/s3.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['S3Conn']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1}, {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_s3conn___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.__init__', {'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0001_s3conn___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_s3conn___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_s3conn___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_s3conn___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_s3conn___open() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.__open__', {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_s3conn___open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_s3conn___open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_s3conn___open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_s3conn___open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__open__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_s3conn___close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.__close__', {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_s3conn___close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_s3conn___close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_s3conn___close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_s3conn___close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.__close__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_s3conn_health() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.health', {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_s3conn_health() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_s3conn_health() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_s3conn_health() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_s3conn_health() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.health', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_s3conn_put() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.put', {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1})


def test_behavior_positive_1__0005_s3conn_put() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_s3conn_put() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_s3conn_put() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_s3conn_put() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.put', 'is_async': False, 'signature': '(self, bucket, fnm, binary)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_s3conn_rm() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.rm', {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1})


def test_behavior_positive_1__0006_s3conn_rm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_s3conn_rm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_s3conn_rm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_s3conn_rm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.rm', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_s3conn_get() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.get', {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1})


def test_behavior_positive_1__0007_s3conn_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_s3conn_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_s3conn_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_s3conn_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_s3conn_obj_exist() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.obj_exist', {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1})


def test_behavior_positive_1__0008_s3conn_obj_exist() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_s3conn_obj_exist() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_s3conn_obj_exist() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_s3conn_obj_exist() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.obj_exist', 'is_async': False, 'signature': '(self, bucket, fnm)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_s3conn_get_presigned_url() -> None:
    assert_function_snapshot(SOURCE_FILE, 'S3Conn.get_presigned_url', {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1})


def test_behavior_positive_1__0009_s3conn_get_presigned_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_s3conn_get_presigned_url() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_s3conn_get_presigned_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_s3conn_get_presigned_url() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'S3Conn.get_presigned_url', 'is_async': False, 'signature': '(self, bucket, fnm, expires)', 'occurrence': 1}, variant=2)
