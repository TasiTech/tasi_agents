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

MODULE_PATH = "src.agent.skills.webapp-testing.scripts.with_server"
SOURCE_FILE = "src/agent/skills/webapp-testing/scripts/with_server.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['is_server_ready', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_is_server_ready() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_server_ready', {'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1})


def test_behavior_positive_1__0001_is_server_ready() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_is_server_ready() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_is_server_ready() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_is_server_ready() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_server_ready', 'is_async': False, 'signature': '(port, timeout = 30)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0002_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
