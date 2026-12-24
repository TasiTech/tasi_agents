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

MODULE_PATH = "src.cli.kb_cli"
SOURCE_FILE = "src/cli/kb_cli.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_backend', 'show_logo', 'check_tasks_info', 'kb_add', 'kb_retrieval', 'kb_picture_retrieval', 'kb_delete_doc', 'kb_delete']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_backend', 'is_async': False, 'signature': '() -> DesktopLocalBackend', 'occurrence': 1}, {'qualname': 'show_logo', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1}, {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1}, {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1}, {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1}]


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


def test_function_snapshot__0003_check_tasks_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'check_tasks_info', {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0003_check_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_check_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_check_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_check_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'check_tasks_info', 'is_async': False, 'signature': '(task_ids: List[str], user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_kb_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'kb_add', {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0004_kb_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_kb_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_kb_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_kb_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_add', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_kb_retrieval() -> None:
    assert_function_snapshot(SOURCE_FILE, 'kb_retrieval', {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1})


def test_behavior_positive_1__0005_kb_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_kb_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_kb_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_kb_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_kb_picture_retrieval() -> None:
    assert_function_snapshot(SOURCE_FILE, 'kb_picture_retrieval', {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0006_kb_picture_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_kb_picture_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_kb_picture_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_kb_picture_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_picture_retrieval', 'is_async': False, 'signature': '(user_id: str, kb_id: str, picture_url: str = None, picture_data: str = None, top_k: int = 5, doc_ids: List[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_kb_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'kb_delete_doc', {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0007_kb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_kb_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_kb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_kb_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete_doc', 'is_async': False, 'signature': '(user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_kb_delete() -> None:
    assert_function_snapshot(SOURCE_FILE, 'kb_delete', {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0008_kb_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_kb_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_kb_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_kb_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'kb_delete', 'is_async': False, 'signature': '(user_id: str, kb_id: str)', 'occurrence': 1}, variant=2)
