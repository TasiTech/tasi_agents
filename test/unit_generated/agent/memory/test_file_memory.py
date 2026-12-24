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

MODULE_PATH = "src.agent.memory.file_memory"
SOURCE_FILE = "src/agent/memory/file_memory.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['FileMemory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1}, {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_filememory___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileMemory.__init__', {'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_filememory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_filememory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_filememory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_filememory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.__init__', 'is_async': False, 'signature': '(self, *, user_id: str, memory_dir: str, top_k: int = 5) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_filememory__existing_doc_chunks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileMemory._existing_doc_chunks', {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1})


def test_behavior_positive_1__0002_filememory__existing_doc_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_filememory__existing_doc_chunks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_filememory__existing_doc_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_filememory__existing_doc_chunks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory._existing_doc_chunks', 'is_async': False, 'signature': '(self, doc_id: str) -> List[Chunk]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_filememory_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileMemory.add', {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_filememory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_filememory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_filememory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_filememory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_filememory_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'FileMemory.search', {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_filememory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_filememory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_filememory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_filememory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'FileMemory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None, limit: int | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)
