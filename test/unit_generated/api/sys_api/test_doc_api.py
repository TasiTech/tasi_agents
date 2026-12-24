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

MODULE_PATH = "src.api.sys_api.doc_api"
SOURCE_FILE = "src/api/sys_api/doc_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['UploadDocRequest', 'UploadDocResponse', 'DocRequest', 'DocInfosResponse', 'DocInfoResponse', 'upload_doc', 'doc_list', 'doc_info', 'delete_doc']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1}, {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_upload_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'upload_doc', {'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1})


def test_behavior_positive_1__0001_upload_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_upload_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_upload_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_upload_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_doc', 'is_async': True, 'signature': '(data: Annotated[str, Body()], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_doc_list() -> None:
    assert_function_snapshot(SOURCE_FILE, 'doc_list', {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0002_doc_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_doc_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_doc_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_doc_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_list', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_doc_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'doc_info', {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0003_doc_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_doc_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_doc_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_doc_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_info', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_doc', {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0004_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_doc', 'is_async': True, 'signature': '(req: DocRequest = Depends())', 'occurrence': 1}, variant=2)
