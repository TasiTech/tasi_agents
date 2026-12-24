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

MODULE_PATH = "src.agent.skills.humanize-ai-text.scripts.detect"
SOURCE_FILE = "src/agent/skills/humanize-ai-text/scripts/detect.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DetectionResult', 'find_matches', 'detect', 'print_section', 'print_report', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1}, {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1}, {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1}, {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_find_matches() -> None:
    assert_function_snapshot(SOURCE_FILE, 'find_matches', {'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1})


def test_behavior_positive_1__0001_find_matches() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_find_matches() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_find_matches() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_find_matches() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'find_matches', 'is_async': False, 'signature': '(text: str, patterns: list) -> list', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_detect() -> None:
    assert_function_snapshot(SOURCE_FILE, 'detect', {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1})


def test_behavior_positive_1__0002_detect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_detect() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_detect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_detect() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'detect', 'is_async': False, 'signature': '(text: str) -> DetectionResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_print_section() -> None:
    assert_function_snapshot(SOURCE_FILE, 'print_section', {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1})


def test_behavior_positive_1__0003_print_section() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_print_section() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_print_section() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_print_section() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_section', 'is_async': False, 'signature': '(title: str, items: list, replacements: dict = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_print_report() -> None:
    assert_function_snapshot(SOURCE_FILE, 'print_report', {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1})


def test_behavior_positive_1__0004_print_report() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_print_report() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_print_report() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_print_report() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'print_report', 'is_async': False, 'signature': '(r: DetectionResult)', 'occurrence': 1}, variant=2)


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
