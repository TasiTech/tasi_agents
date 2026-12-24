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

MODULE_PATH = "src.audio.ali_qwen_stream_tts_client"
SOURCE_FILE = "src/audio/ali_qwen_stream_tts_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AliQwenStreamTtsClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_aliqwenstreamttsclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient.__init__', {'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_aliqwenstreamttsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_aliqwenstreamttsclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_aliqwenstreamttsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_aliqwenstreamttsclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient.__init__', 'is_async': False, 'signature': '(self, tts_config: Dict[str, Any], tts_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_aliqwenstreamttsclient__open_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._open_connection', {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_aliqwenstreamttsclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_aliqwenstreamttsclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_aliqwenstreamttsclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_aliqwenstreamttsclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_aliqwenstreamttsclient__start_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._start_session', {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_aliqwenstreamttsclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_aliqwenstreamttsclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_aliqwenstreamttsclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_aliqwenstreamttsclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_aliqwenstreamttsclient__stop_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._stop_session', {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_aliqwenstreamttsclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_aliqwenstreamttsclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_aliqwenstreamttsclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_aliqwenstreamttsclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_aliqwenstreamttsclient__close_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._close_connection', {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_aliqwenstreamttsclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_aliqwenstreamttsclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_aliqwenstreamttsclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_aliqwenstreamttsclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_aliqwenstreamttsclient__run_ws() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._run_ws', {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_aliqwenstreamttsclient__run_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_aliqwenstreamttsclient__run_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_aliqwenstreamttsclient__run_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_aliqwenstreamttsclient__run_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_aliqwenstreamttsclient__on_open() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._on_open', {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1})


def test_behavior_positive_1__0007_aliqwenstreamttsclient__on_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_aliqwenstreamttsclient__on_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_aliqwenstreamttsclient__on_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_aliqwenstreamttsclient__on_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_aliqwenstreamttsclient__on_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._on_message', {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1})


def test_behavior_positive_1__0008_aliqwenstreamttsclient__on_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_aliqwenstreamttsclient__on_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_aliqwenstreamttsclient__on_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_aliqwenstreamttsclient__on_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_aliqwenstreamttsclient__on_error() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._on_error', {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1})


def test_behavior_positive_1__0009_aliqwenstreamttsclient__on_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_aliqwenstreamttsclient__on_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_aliqwenstreamttsclient__on_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_aliqwenstreamttsclient__on_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_aliqwenstreamttsclient__on_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._on_close', {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1})


def test_behavior_positive_1__0010_aliqwenstreamttsclient__on_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_aliqwenstreamttsclient__on_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_aliqwenstreamttsclient__on_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_aliqwenstreamttsclient__on_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_aliqwenstreamttsclient__process_tts_msg() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._process_tts_msg', {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1})


def test_behavior_positive_1__0011_aliqwenstreamttsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_aliqwenstreamttsclient__process_tts_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_aliqwenstreamttsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_aliqwenstreamttsclient__process_tts_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._process_tts_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_aliqwenstreamttsclient__on_eos() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._on_eos', {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0012_aliqwenstreamttsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_aliqwenstreamttsclient__on_eos() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_aliqwenstreamttsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_aliqwenstreamttsclient__on_eos() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._on_eos', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_aliqwenstreamttsclient__send_msg() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._send_msg', {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1})


def test_behavior_positive_1__0013_aliqwenstreamttsclient__send_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_aliqwenstreamttsclient__send_msg() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_aliqwenstreamttsclient__send_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_aliqwenstreamttsclient__send_msg() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_msg', 'is_async': False, 'signature': '(self, tts_msg: TtsInputMessage)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_aliqwenstreamttsclient__update_session_emotion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._update_session_emotion', {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1})


def test_behavior_positive_1__0014_aliqwenstreamttsclient__update_session_emotion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_aliqwenstreamttsclient__update_session_emotion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_aliqwenstreamttsclient__update_session_emotion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_aliqwenstreamttsclient__update_session_emotion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._update_session_emotion', 'is_async': False, 'signature': '(self, emotion: Optional[str], speed: Optional[float] = None, volume: Optional[float] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_aliqwenstreamttsclient__send_session_finish() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._send_session_finish', {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0015_aliqwenstreamttsclient__send_session_finish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_aliqwenstreamttsclient__send_session_finish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_aliqwenstreamttsclient__send_session_finish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_aliqwenstreamttsclient__send_session_finish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_aliqwenstreamttsclient__close_ws() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._close_ws', {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0016_aliqwenstreamttsclient__close_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_aliqwenstreamttsclient__close_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_aliqwenstreamttsclient__close_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_aliqwenstreamttsclient__close_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_aliqwenstreamttsclient__join_ws_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._join_ws_thread', {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0017_aliqwenstreamttsclient__join_ws_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_aliqwenstreamttsclient__join_ws_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_aliqwenstreamttsclient__join_ws_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_aliqwenstreamttsclient__join_ws_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_aliqwenstreamttsclient__extract_audio_base64() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamTtsClient._extract_audio_base64', {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0018_aliqwenstreamttsclient__extract_audio_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_aliqwenstreamttsclient__extract_audio_base64() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_aliqwenstreamttsclient__extract_audio_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_aliqwenstreamttsclient__extract_audio_base64() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamTtsClient._extract_audio_base64', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> Optional[str]', 'occurrence': 1}, variant=2)
