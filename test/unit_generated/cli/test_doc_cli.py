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

MODULE_PATH = "src.cli.doc_cli"
SOURCE_FILE = "src/cli/doc_cli.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_backend', 'show_logo', 'upload_doc', 'doc_list', 'delete_doc', 'doc_info']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1}, {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_backend() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_backend', {'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1})


def test_behavior_positive_1__0001_get_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_show_logo() -> None:
    assert_function_snapshot(SOURCE_FILE, 'show_logo', {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0002_show_logo() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_show_logo() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_show_logo() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_show_logo() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_upload_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'upload_doc', {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1})


def test_behavior_positive_1__0003_upload_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_upload_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_upload_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_upload_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': False, 'signature': '(user_id: str, file_paths: List[str])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_doc_list() -> None:
    assert_function_snapshot(SOURCE_FILE, 'doc_list', {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0004_doc_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_doc_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_doc_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_doc_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_doc', {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0005_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_doc_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'doc_info', {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0006_doc_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_doc_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_doc_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_doc_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': False, 'signature': '(user_id: str, doc_id: str)', 'occurrence': 1}, variant=2)
