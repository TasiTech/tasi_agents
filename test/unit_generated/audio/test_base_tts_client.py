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

MODULE_PATH = "src.audio.base_tts_client"
SOURCE_FILE = "src/audio/base_tts_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseTTSClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_basettsclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.__init__', {'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_basettsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_basettsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_basettsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_basettsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.__init__', 'is_async': False, 'signature': '(self, tts_config, tts_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_basettsclient_open() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.open', {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_basettsclient_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_basettsclient_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_basettsclient_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_basettsclient_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_basettsclient_start() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.start', {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_basettsclient_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_basettsclient_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_basettsclient_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_basettsclient_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_basettsclient_stop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.stop', {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_basettsclient_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_basettsclient_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_basettsclient_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_basettsclient_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_basettsclient_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.close', {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_basettsclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_basettsclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_basettsclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_basettsclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_basettsclient_synthesize_stream() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.synthesize_stream', {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1})


def test_behavior_positive_1__0006_basettsclient_synthesize_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_basettsclient_synthesize_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_basettsclient_synthesize_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_basettsclient_synthesize_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize_stream', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_basettsclient_synthesize() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.synthesize', {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1})


def test_behavior_positive_1__0007_basettsclient_synthesize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_basettsclient_synthesize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_basettsclient_synthesize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_basettsclient_synthesize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.synthesize', 'is_async': False, 'signature': '(self, tts_messages: list[TtsInputMessage])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_basettsclient_is_running() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.is_running', {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0008_basettsclient_is_running() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_basettsclient_is_running() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_basettsclient_is_running() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_basettsclient_is_running() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.is_running', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_basettsclient__fire_callback() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._fire_callback', {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1})


def test_behavior_positive_1__0009_basettsclient__fire_callback() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_basettsclient__fire_callback() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_basettsclient__fire_callback() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_basettsclient__fire_callback() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._fire_callback', 'is_async': False, 'signature': '(self, data)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_basettsclient_clear_buffer() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient.clear_buffer', {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_basettsclient_clear_buffer() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_basettsclient_clear_buffer() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_basettsclient_clear_buffer() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_basettsclient_clear_buffer() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient.clear_buffer', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_basettsclient__start_worker_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._start_worker_thread', {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_basettsclient__start_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_basettsclient__start_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_basettsclient__start_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_basettsclient__start_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_basettsclient__join_worker_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._join_worker_thread', {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0012_basettsclient__join_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_basettsclient__join_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_basettsclient__join_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_basettsclient__join_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_basettsclient__merger_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._merger_loop', {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0013_basettsclient__merger_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_basettsclient__merger_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_basettsclient__merger_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_basettsclient__merger_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._merger_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_basettsclient__worker_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._worker_loop', {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0014_basettsclient__worker_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_basettsclient__worker_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_basettsclient__worker_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_basettsclient__worker_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_basettsclient__process_tts_msg() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._process_tts_msg', {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1})


def test_behavior_positive_1__0015_basettsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_basettsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_basettsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_basettsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_basettsclient__on_eos() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._on_eos', {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0016_basettsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_basettsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_basettsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_basettsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_basettsclient__start_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._start_session', {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0017_basettsclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_basettsclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_basettsclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_basettsclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_basettsclient__stop_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._stop_session', {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0018_basettsclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_basettsclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_basettsclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_basettsclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_basettsclient__open_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._open_connection', {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0019_basettsclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_basettsclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_basettsclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_basettsclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_basettsclient__close_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseTTSClient._close_connection', {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0020_basettsclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_basettsclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_basettsclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_basettsclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseTTSClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
