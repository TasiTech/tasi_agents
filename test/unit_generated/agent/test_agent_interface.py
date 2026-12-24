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

MODULE_PATH = "src.agent.agent_interface"
SOURCE_FILE = "src/agent/agent_interface.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['Agent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1}, {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_agent_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Agent.description', {'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_agent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_agent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_agent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_agent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_agent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Agent.generate', {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1})


def test_behavior_positive_1__0002_agent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_agent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_agent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_agent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[list[dict[str, Any]]] = None) -> Iterable[ChunkMessage]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_agent_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'Agent.close', {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0003_agent_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_agent_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_agent_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_agent_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'Agent.close', 'is_async': True, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)
