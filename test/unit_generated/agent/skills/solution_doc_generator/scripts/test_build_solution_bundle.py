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

MODULE_PATH = "src.agent.skills.solution-doc-generator.scripts.build_solution_bundle"
SOURCE_FILE = "src/agent/skills/solution-doc-generator/scripts/build_solution_bundle.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['parse_args', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_parse_args() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_args', {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1})


def test_behavior_positive_1__0001_parse_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_parse_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_parse_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_parse_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_args', 'is_async': False, 'signature': '(argv: list[str]) -> argparse.Namespace', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1})


def test_behavior_positive_1__0002_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '(argv: list[str]) -> int', 'occurrence': 1}, variant=2)
