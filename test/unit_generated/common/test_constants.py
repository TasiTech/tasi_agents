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

MODULE_PATH = "src.common.constants"
SOURCE_FILE = "src/common/constants.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AppType', 'ResponseMessageType', 'EventMessages', 'EmotionType', 'AsrClientState', 'TTSClientState', 'AppState', 'UserOperResultCode', 'OrgOperResultCode', 'AssistantOperResultCode', 'KnowledgeBaseOperResultCode', 'DocumentOperResultCode', 'ConversationOperResultCode', 'LLMSOperResultCode', 'AgentOperatorResultCode', 'KBOperResultCode']
EXPECTED_FUNCTION_SNAPSHOTS = []


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)


def test_no_functions_in_source() -> None:
    assert_function_count_snapshot(SOURCE_FILE, 0)
