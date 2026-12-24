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

MODULE_PATH = "src.audio.ali_qwen_asr_client"
SOURCE_FILE = "src/audio/ali_qwen_asr_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AliQwenAsrClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1}, {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_aliqwenasrclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenAsrClient.__init__', {'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_aliqwenasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_aliqwenasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_aliqwenasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_aliqwenasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_aliqwenasrclient__process_audio() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenAsrClient._process_audio', {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0002_aliqwenasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_aliqwenasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_aliqwenasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_aliqwenasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_aliqwenasrclient__extract_asr_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenAsrClient._extract_asr_message', {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1})


def test_behavior_positive_1__0003_aliqwenasrclient__extract_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_aliqwenasrclient__extract_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_aliqwenasrclient__extract_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_aliqwenasrclient__extract_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_aliqwenasrclient__normalize_language() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenAsrClient._normalize_language', {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_aliqwenasrclient__normalize_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_aliqwenasrclient__normalize_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_aliqwenasrclient__normalize_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_aliqwenasrclient__normalize_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=2)
