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

MODULE_PATH = "src.agent.functions.baidu_search"
SOURCE_FILE = "src/agent/functions/baidu_search.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['baidu_search']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_baidu_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'baidu_search', {'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_baidu_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_baidu_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_baidu_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_baidu_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'baidu_search', 'is_async': False, 'signature': '(keywords: str, num: int = 10) -> str', 'occurrence': 1}, variant=2)
