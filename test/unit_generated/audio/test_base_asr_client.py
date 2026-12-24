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

MODULE_PATH = "src.audio.base_asr_client"
SOURCE_FILE = "src/audio/base_asr_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['BaseASRClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1}, {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_baseasrclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.__init__', {'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_baseasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_baseasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_baseasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_baseasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.__init__', 'is_async': False, 'signature': '(self, asr_config, asr_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_baseasrclient_open() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.open', {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_baseasrclient_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_baseasrclient_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_baseasrclient_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_baseasrclient_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.open', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_baseasrclient_start() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.start', {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_baseasrclient_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_baseasrclient_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_baseasrclient_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_baseasrclient_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.start', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_baseasrclient_stop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.stop', {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_baseasrclient_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_baseasrclient_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_baseasrclient_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_baseasrclient_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.stop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_baseasrclient_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.close', {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_baseasrclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_baseasrclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_baseasrclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_baseasrclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_baseasrclient_recognize_stream() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.recognize_stream', {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0006_baseasrclient_recognize_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_baseasrclient_recognize_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_baseasrclient_recognize_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_baseasrclient_recognize_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize_stream', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_baseasrclient_recognize() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.recognize', {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0007_baseasrclient_recognize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_baseasrclient_recognize() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_baseasrclient_recognize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_baseasrclient_recognize() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.recognize', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_baseasrclient_is_running() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient.is_running', {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0008_baseasrclient_is_running() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_baseasrclient_is_running() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_baseasrclient_is_running() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_baseasrclient_is_running() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient.is_running', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_baseasrclient__start_worker_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._start_worker_thread', {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0009_baseasrclient__start_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_baseasrclient__start_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_baseasrclient__start_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_baseasrclient__start_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_baseasrclient__join_worker_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._join_worker_thread', {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_baseasrclient__join_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_baseasrclient__join_worker_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_baseasrclient__join_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_baseasrclient__join_worker_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._join_worker_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_baseasrclient__worker_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._worker_loop', {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0011_baseasrclient__worker_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_baseasrclient__worker_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_baseasrclient__worker_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_baseasrclient__worker_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._worker_loop', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_baseasrclient__process_audio() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._process_audio', {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0012_baseasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_baseasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_baseasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_baseasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes, mode: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_baseasrclient__open_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._open_connection', {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0013_baseasrclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_baseasrclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_baseasrclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_baseasrclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_baseasrclient__start_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._start_session', {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0014_baseasrclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_baseasrclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_baseasrclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_baseasrclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_baseasrclient__stop_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._stop_session', {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0015_baseasrclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_baseasrclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_baseasrclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_baseasrclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_baseasrclient__close_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseASRClient._close_connection', {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0016_baseasrclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_baseasrclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_baseasrclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_baseasrclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseASRClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
