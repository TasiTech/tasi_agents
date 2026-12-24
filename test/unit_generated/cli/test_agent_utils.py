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

MODULE_PATH = "src.cli.agent_utils"
SOURCE_FILE = "src/cli/agent_utils.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['fetch_agent_names', 'resolve_agent_name']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1}, {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_fetch_agent_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fetch_agent_names', {'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0001_fetch_agent_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_fetch_agent_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_fetch_agent_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_fetch_agent_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_agent_names', 'is_async': False, 'signature': '(backend: DesktopLocalBackend, user_id: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_resolve_agent_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_agent_name', {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_resolve_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_resolve_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_resolve_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_resolve_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_agent_name', 'is_async': False, 'signature': '(*, console: Console, backend: DesktopLocalBackend, user_id: str, agent_name: Optional[str]) -> str', 'occurrence': 1}, variant=2)
