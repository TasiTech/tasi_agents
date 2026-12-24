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

MODULE_PATH = "src.api.sys_api.history_api"
SOURCE_FILE = "src/api/sys_api/history_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AppendHistoryRequest', 'DeleteHistoryRequest', 'LoadHistoryResponse', 'HistorySessionsResponse', 'DeleteHistoryResponse', '_require_user_id', 'append_history_api', 'get_history_api', 'get_history_sessions_api', 'delete_history_api']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1}, {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1}, {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_require_user_id() -> None:
    assert_function_snapshot(SOURCE_FILE, '_require_user_id', {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_require_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_require_user_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_require_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_require_user_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_require_user_id', 'is_async': False, 'signature': '(user_id: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_append_history_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'append_history_api', {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0002_append_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_append_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_append_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_append_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_api', 'is_async': True, 'signature': "(req: Annotated[AppendHistoryRequest, 'AppendHistoryRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_get_history_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_history_api', {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1})


def test_behavior_positive_1__0003_get_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_get_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_get_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_get_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_api', 'is_async': True, 'signature': "(user_id: str, session_id: str = '', limit: Optional[int] = 100)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_get_history_sessions_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_history_sessions_api', {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0004_get_history_sessions_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_get_history_sessions_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_get_history_sessions_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_get_history_sessions_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_history_sessions_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_delete_history_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_history_api', {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0005_delete_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_delete_history_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_delete_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_delete_history_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_api', 'is_async': True, 'signature': "(req: Annotated[DeleteHistoryRequest, 'DeleteHistoryRequest description'])", 'occurrence': 1}, variant=2)
