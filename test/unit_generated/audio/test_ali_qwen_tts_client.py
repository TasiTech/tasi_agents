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

MODULE_PATH = "src.audio.ali_qwen_tts_client"
SOURCE_FILE = "src/audio/ali_qwen_tts_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AliQwenTtsClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1}, {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_aliqwenttsclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenTtsClient.__init__', {'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_aliqwenttsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_aliqwenttsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_aliqwenttsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_aliqwenttsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_aliqwenttsclient__process_tts_msg() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenTtsClient._process_tts_msg', {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1})


def test_behavior_positive_1__0002_aliqwenttsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_aliqwenttsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_aliqwenttsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_aliqwenttsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_aliqwenttsclient__on_eos() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenTtsClient._on_eos', {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_aliqwenttsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_aliqwenttsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_aliqwenttsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_aliqwenttsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_aliqwenttsclient__extract_audio_bytes() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenTtsClient._extract_audio_bytes', {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1})


def test_behavior_positive_1__0004_aliqwenttsclient__extract_audio_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_aliqwenttsclient__extract_audio_bytes() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_aliqwenttsclient__extract_audio_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_aliqwenttsclient__extract_audio_bytes() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._extract_audio_bytes', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[bytes]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_aliqwenttsclient__wav_bytes_to_pcm() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenTtsClient._wav_bytes_to_pcm', {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1})


def test_behavior_positive_1__0005_aliqwenttsclient__wav_bytes_to_pcm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_aliqwenttsclient__wav_bytes_to_pcm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_aliqwenttsclient__wav_bytes_to_pcm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_aliqwenttsclient__wav_bytes_to_pcm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenTtsClient._wav_bytes_to_pcm', 'is_async': False, 'signature': '(self, wav_bytes: bytes) -> Optional[bytes]', 'occurrence': 1}, variant=2)
