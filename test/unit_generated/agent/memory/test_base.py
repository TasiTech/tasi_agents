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

MODULE_PATH = "src.agent.memory.base"
SOURCE_FILE = "src/agent/memory/base.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseMemory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1}, {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1}, {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1}, {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1}, {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1}, {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1}, {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_basememory___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory.__init__', {'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_basememory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_basememory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_basememory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_basememory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_basememory__normalize_messages() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._normalize_messages', {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1})


def test_behavior_positive_1__0002_basememory__normalize_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_basememory__normalize_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_basememory__normalize_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_basememory__normalize_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._normalize_messages', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> List[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_basememory__messages_to_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._messages_to_text', {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_basememory__messages_to_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_basememory__messages_to_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_basememory__messages_to_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_basememory__messages_to_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._messages_to_text', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_basememory__sanitize_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._sanitize_id', {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1})


def test_behavior_positive_1__0004_basememory__sanitize_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_basememory__sanitize_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_basememory__sanitize_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_basememory__sanitize_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._sanitize_id', 'is_async': False, 'signature': "(self, value: str, default: str = 'default_session') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_basememory__session_doc_id() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._session_doc_id', {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_basememory__session_doc_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_basememory__session_doc_id() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_basememory__session_doc_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_basememory__session_doc_id() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._session_doc_id', 'is_async': False, 'signature': '(self, session_id: str | None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_basememory__memory_metadata() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._memory_metadata', {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_basememory__memory_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_basememory__memory_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_basememory__memory_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_basememory__memory_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._memory_metadata', 'is_async': False, 'signature': '(self, *, doc_id: str, session_id: str | None, normalized: List[Dict[str, str]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_basememory__build_memory_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._build_memory_chunk', {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1})


def test_behavior_positive_1__0007_basememory__build_memory_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_basememory__build_memory_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_basememory__build_memory_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_basememory__build_memory_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._build_memory_chunk', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], session_id: str | None = None) -> Chunk', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_basememory__wrap_results() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory._wrap_results', {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1})


def test_behavior_positive_1__0008_basememory__wrap_results() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_basememory__wrap_results() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_basememory__wrap_results() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_basememory__wrap_results() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory._wrap_results', 'is_async': False, 'signature': '(self, search_results: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_basememory_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory.add', {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0009_basememory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_basememory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_basememory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_basememory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_basememory_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseMemory.search', {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0010_basememory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_basememory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_basememory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_basememory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)
