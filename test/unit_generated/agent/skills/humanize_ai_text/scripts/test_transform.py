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

MODULE_PATH = "src.agent.skills.humanize-ai-text.scripts.transform"
SOURCE_FILE = "src/agent/skills/humanize-ai-text/scripts/transform.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['replace_bounded', 'apply_replacements', 'fix_quotes', 'remove_chatbot_sentences', 'strip_markdown', 'reduce_em_dashes', 'remove_citations', 'simplify_ing', 'clean', 'transform', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1}, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1}, {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1}, {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1}, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_replace_bounded() -> None:
    assert_function_snapshot(SOURCE_FILE, 'replace_bounded', {'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1})


def test_behavior_positive_1__0001_replace_bounded() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_replace_bounded() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_replace_bounded() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_replace_bounded() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'replace_bounded', 'is_async': False, 'signature': '(text: str, old: str, new: str) -> tuple[str, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_apply_replacements() -> None:
    assert_function_snapshot(SOURCE_FILE, 'apply_replacements', {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0002_apply_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_apply_replacements() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_apply_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_apply_replacements() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'apply_replacements', 'is_async': False, 'signature': '(text: str, replacements: dict) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_fix_quotes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'fix_quotes', {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1})


def test_behavior_positive_1__0003_fix_quotes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_fix_quotes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_fix_quotes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_fix_quotes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'fix_quotes', 'is_async': False, 'signature': '(text: str) -> tuple[str, bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_remove_chatbot_sentences() -> None:
    assert_function_snapshot(SOURCE_FILE, 'remove_chatbot_sentences', {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0004_remove_chatbot_sentences() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_remove_chatbot_sentences() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_remove_chatbot_sentences() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_remove_chatbot_sentences() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_chatbot_sentences', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_strip_markdown() -> None:
    assert_function_snapshot(SOURCE_FILE, 'strip_markdown', {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0005_strip_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_strip_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_strip_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_strip_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_markdown', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_reduce_em_dashes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'reduce_em_dashes', {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1})


def test_behavior_positive_1__0006_reduce_em_dashes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_reduce_em_dashes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_reduce_em_dashes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_reduce_em_dashes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'reduce_em_dashes', 'is_async': False, 'signature': '(text: str) -> tuple[str, int]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_remove_citations() -> None:
    assert_function_snapshot(SOURCE_FILE, 'remove_citations', {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0007_remove_citations() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_remove_citations() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_remove_citations() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_remove_citations() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'remove_citations', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_simplify_ing() -> None:
    assert_function_snapshot(SOURCE_FILE, 'simplify_ing', {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0008_simplify_ing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_simplify_ing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_simplify_ing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_simplify_ing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'simplify_ing', 'is_async': False, 'signature': '(text: str) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_clean() -> None:
    assert_function_snapshot(SOURCE_FILE, 'clean', {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_clean() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_clean() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_clean() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_clean() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'clean', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_transform() -> None:
    assert_function_snapshot(SOURCE_FILE, 'transform', {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1})


def test_behavior_positive_1__0010_transform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_transform() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_transform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_transform() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'transform', 'is_async': False, 'signature': '(text: str, aggressive: bool = False) -> tuple[str, list]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0011_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
