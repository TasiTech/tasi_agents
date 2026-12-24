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

MODULE_PATH = "src.agent.skills.document-skills.pptx.ooxml.scripts.validation.redlining"
SOURCE_FILE = "src/agent/skills/document-skills/pptx/ooxml/scripts/validation/redlining.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['RedliningValidator']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1}, {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_redliningvalidator___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator.__init__', {'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1})


def test_behavior_positive_1__0001_redliningvalidator___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_redliningvalidator___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_redliningvalidator___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_redliningvalidator___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.__init__', 'is_async': False, 'signature': '(self, unpacked_dir, original_docx, verbose = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_redliningvalidator_validate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator.validate', {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_redliningvalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_redliningvalidator_validate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_redliningvalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_redliningvalidator_validate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator.validate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_redliningvalidator__generate_detailed_diff() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator._generate_detailed_diff', {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1})


def test_behavior_positive_1__0003_redliningvalidator__generate_detailed_diff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_redliningvalidator__generate_detailed_diff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_redliningvalidator__generate_detailed_diff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_redliningvalidator__generate_detailed_diff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._generate_detailed_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_redliningvalidator__get_git_word_diff() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator._get_git_word_diff', {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1})


def test_behavior_positive_1__0004_redliningvalidator__get_git_word_diff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_redliningvalidator__get_git_word_diff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_redliningvalidator__get_git_word_diff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_redliningvalidator__get_git_word_diff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._get_git_word_diff', 'is_async': False, 'signature': '(self, original_text, modified_text)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_redliningvalidator__remove_claude_tracked_changes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator._remove_claude_tracked_changes', {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1})


def test_behavior_positive_1__0005_redliningvalidator__remove_claude_tracked_changes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_redliningvalidator__remove_claude_tracked_changes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_redliningvalidator__remove_claude_tracked_changes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_redliningvalidator__remove_claude_tracked_changes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._remove_claude_tracked_changes', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_redliningvalidator__extract_text_content() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedliningValidator._extract_text_content', {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1})


def test_behavior_positive_1__0006_redliningvalidator__extract_text_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_redliningvalidator__extract_text_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_redliningvalidator__extract_text_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_redliningvalidator__extract_text_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedliningValidator._extract_text_content', 'is_async': False, 'signature': '(self, root)', 'occurrence': 1}, variant=2)
