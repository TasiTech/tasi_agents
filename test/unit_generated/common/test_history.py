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

MODULE_PATH = "src.common.history"
SOURCE_FILE = "src/common/history.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_resolve_history_path', 'append_history_record', 'load_history_records', 'list_history_sessions', 'delete_history_records']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1}, {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1}, {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1}, {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1}, {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_resolve_history_path() -> None:
    assert_function_snapshot(SOURCE_FILE, '_resolve_history_path', {'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1})


def test_behavior_positive_1__0001_resolve_history_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_resolve_history_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_resolve_history_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_resolve_history_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_resolve_history_path', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> Path", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_append_history_record() -> None:
    assert_function_snapshot(SOURCE_FILE, 'append_history_record', {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1})


def test_behavior_positive_1__0002_append_history_record() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_append_history_record() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_append_history_record() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_append_history_record() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'append_history_record', 'is_async': False, 'signature': "(record_type: str, text: Any, *, user_id: str = '', session_id: str = '', agent_name: str = '', source: str = '', extra: Optional[Dict[str, Any]] = None, file_path: Optional[Path] = None) -> Optional[Path]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_load_history_records() -> None:
    assert_function_snapshot(SOURCE_FILE, 'load_history_records', {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1})


def test_behavior_positive_1__0003_load_history_records() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_load_history_records() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_load_history_records() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_load_history_records() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'load_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', limit: Optional[int] = 100, file_path: Optional[Path] = None) -> List[Dict[str, Any]]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_list_history_sessions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'list_history_sessions', {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0004_list_history_sessions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_list_history_sessions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_list_history_sessions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_list_history_sessions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'list_history_sessions', 'is_async': False, 'signature': "(*, user_id: str = '', file_path: Optional[Path] = None) -> List[str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_delete_history_records() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_history_records', {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1})


def test_behavior_positive_1__0005_delete_history_records() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_delete_history_records() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_delete_history_records() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_delete_history_records() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_history_records', 'is_async': False, 'signature': "(*, user_id: str = '', session_id: str = '', file_path: Optional[Path] = None) -> int", 'occurrence': 1}, variant=2)
