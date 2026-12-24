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

MODULE_PATH = "src.agent.skills.github-ai-trends.scripts.fetch_trends"
SOURCE_FILE = "src/agent/skills/github-ai-trends/scripts/fetch_trends.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['gh_search', 'fetch_trending', 'fmt_num', 'format_output', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1}, {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1}, {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1}, {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_gh_search() -> None:
    assert_function_snapshot(SOURCE_FILE, 'gh_search', {'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_gh_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_gh_search() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_gh_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_gh_search() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'gh_search', 'is_async': False, 'signature': "(query, sort = 'stars', order = 'desc', per_page = 30, token = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_fetch_trending() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fetch_trending', {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1})


def test_behavior_positive_1__0002_fetch_trending() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_fetch_trending() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_fetch_trending() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_fetch_trending() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fetch_trending', 'is_async': False, 'signature': "(period = 'weekly', limit = 30, token = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_fmt_num() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fmt_num', {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1})


def test_behavior_positive_1__0003_fmt_num() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_fmt_num() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_fmt_num() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_fmt_num() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fmt_num', 'is_async': False, 'signature': '(n)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_format_output() -> None:
    assert_function_snapshot(SOURCE_FILE, 'format_output', {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1})


def test_behavior_positive_1__0004_format_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_format_output() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_format_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_format_output() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'format_output', 'is_async': False, 'signature': '(repos, period)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0005_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
