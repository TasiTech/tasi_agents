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

MODULE_PATH = "src.apps.bi_streaming_app"
SOURCE_FILE = "src/apps/bi_streaming_app.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BiStreamingApp']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1}, {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1}, {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1}, {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_bistreamingapp___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.__init__', {'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1})


def test_behavior_positive_1__0001_bistreamingapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_bistreamingapp___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_bistreamingapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_bistreamingapp___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.__init__', 'is_async': False, 'signature': '(self, ws: WebSocket)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_bistreamingapp__cleanup_if_closed() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._cleanup_if_closed', {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_bistreamingapp__cleanup_if_closed() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_bistreamingapp__cleanup_if_closed() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_bistreamingapp__cleanup_if_closed() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_bistreamingapp__cleanup_if_closed() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._cleanup_if_closed', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_bistreamingapp__normalize_interrupt_text() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._normalize_interrupt_text', {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_bistreamingapp__normalize_interrupt_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_bistreamingapp__normalize_interrupt_text() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_bistreamingapp__normalize_interrupt_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_bistreamingapp__normalize_interrupt_text() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._normalize_interrupt_text', 'is_async': False, 'signature': '(text: str | None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_bistreamingapp__has_complete_interrupt_intent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._has_complete_interrupt_intent', {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0004_bistreamingapp__has_complete_interrupt_intent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_bistreamingapp__has_complete_interrupt_intent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_bistreamingapp__has_complete_interrupt_intent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_bistreamingapp__has_complete_interrupt_intent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._has_complete_interrupt_intent', 'is_async': False, 'signature': '(cls, text: str, normalized_text: str | None = None) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_bistreamingapp_should_interrupt() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.should_interrupt', {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1})


def test_behavior_positive_1__0005_bistreamingapp_should_interrupt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_bistreamingapp_should_interrupt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_bistreamingapp_should_interrupt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_bistreamingapp_should_interrupt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.should_interrupt', 'is_async': False, 'signature': '(cls, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_bistreamingapp__is_duplicate_asr_final() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._is_duplicate_asr_final', {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0006_bistreamingapp__is_duplicate_asr_final() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_bistreamingapp__is_duplicate_asr_final() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_bistreamingapp__is_duplicate_asr_final() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_bistreamingapp__is_duplicate_asr_final() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._is_duplicate_asr_final', 'is_async': False, 'signature': '(self, text: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_bistreamingapp_on_asr_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.on_asr_message', {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0007_bistreamingapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_bistreamingapp_on_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_bistreamingapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_bistreamingapp_on_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_asr_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_bistreamingapp_on_tts_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.on_tts_message', {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1})


def test_behavior_positive_1__0008_bistreamingapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_bistreamingapp_on_tts_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_bistreamingapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_bistreamingapp_on_tts_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.on_tts_message', 'is_async': False, 'signature': '(self, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_bistreamingapp_run() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.run', {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_bistreamingapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_bistreamingapp_run() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_bistreamingapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_bistreamingapp_run() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.run', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_bistreamingapp__listen_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._listen_loop', {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_bistreamingapp__listen_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_bistreamingapp__listen_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_bistreamingapp__listen_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_bistreamingapp__listen_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._listen_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_bistreamingapp__response_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._response_loop', {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_bistreamingapp__response_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_bistreamingapp__response_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_bistreamingapp__response_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_bistreamingapp__response_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._response_loop', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_bistreamingapp__generate_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp._generate_loop', {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0012_bistreamingapp__generate_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_bistreamingapp__generate_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_bistreamingapp__generate_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_bistreamingapp__generate_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp._generate_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_bistreamingapp_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.close', {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0013_bistreamingapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_bistreamingapp_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_bistreamingapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_bistreamingapp_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_bistreamingapp_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.generate', {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0014_bistreamingapp_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_bistreamingapp_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_bistreamingapp_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_bistreamingapp_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.generate', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_bistreamingapp_listen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.listen', {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0015_bistreamingapp_listen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_bistreamingapp_listen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_bistreamingapp_listen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_bistreamingapp_listen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.listen', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_bistreamingapp_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BiStreamingApp.response', {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0016_bistreamingapp_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_bistreamingapp_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_bistreamingapp_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_bistreamingapp_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BiStreamingApp.response', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)
