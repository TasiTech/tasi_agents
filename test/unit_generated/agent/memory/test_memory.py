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

MODULE_PATH = "src.agent.memory.memory"
SOURCE_FILE = "src/agent/memory/memory.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['Memory']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1}, {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1}, {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1}, {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_memory___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Memory.__init__', {'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_memory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_memory___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_memory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_memory___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.__init__', 'is_async': False, 'signature': '(self, config: Dict[str, Any] | None = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_memory_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Memory.from_config', {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1})


def test_behavior_positive_1__0002_memory_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_memory_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_memory_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_memory_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.from_config', 'is_async': False, 'signature': "(cls, config: Dict[str, Any] | None = None) -> 'Memory'", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_memory__ensure_backend() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Memory._ensure_backend', {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1})


def test_behavior_positive_1__0003_memory__ensure_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_memory__ensure_backend() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_memory__ensure_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_memory__ensure_backend() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory._ensure_backend', 'is_async': False, 'signature': '(self, user_id: str | None = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_memory_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Memory.add', {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_memory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_memory_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_memory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_memory_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.add', 'is_async': False, 'signature': '(self, messages: Iterable[Dict[str, Any]], user_id: str | None = None, session_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_memory_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Memory.search', {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0005_memory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_memory_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_memory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_memory_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Memory.search', 'is_async': False, 'signature': '(self, query: str, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)
