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

MODULE_PATH = "src.audio.ali_qwen_stream_asr_client"
SOURCE_FILE = "src/audio/ali_qwen_stream_asr_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AliQwenStreamAsrClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1}, {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_aliqwenstreamasrclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient.__init__', {'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_aliqwenstreamasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_aliqwenstreamasrclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_aliqwenstreamasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_aliqwenstreamasrclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient.__init__', 'is_async': False, 'signature': '(self, asr_config: Dict[str, Any], asr_callback = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_aliqwenstreamasrclient__open_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._open_connection', {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_aliqwenstreamasrclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_aliqwenstreamasrclient__open_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_aliqwenstreamasrclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_aliqwenstreamasrclient__open_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._open_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_aliqwenstreamasrclient__start_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._start_session', {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_aliqwenstreamasrclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_aliqwenstreamasrclient__start_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_aliqwenstreamasrclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_aliqwenstreamasrclient__start_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._start_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_aliqwenstreamasrclient__stop_session() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._stop_session', {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_aliqwenstreamasrclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_aliqwenstreamasrclient__stop_session() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_aliqwenstreamasrclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_aliqwenstreamasrclient__stop_session() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._stop_session', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_aliqwenstreamasrclient__close_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._close_connection', {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0005_aliqwenstreamasrclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_aliqwenstreamasrclient__close_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_aliqwenstreamasrclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_aliqwenstreamasrclient__close_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_connection', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_aliqwenstreamasrclient__run_ws() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._run_ws', {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0006_aliqwenstreamasrclient__run_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_aliqwenstreamasrclient__run_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_aliqwenstreamasrclient__run_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_aliqwenstreamasrclient__run_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._run_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_aliqwenstreamasrclient__on_open() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._on_open', {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1})


def test_behavior_positive_1__0007_aliqwenstreamasrclient__on_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_aliqwenstreamasrclient__on_open() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_aliqwenstreamasrclient__on_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_aliqwenstreamasrclient__on_open() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_open', 'is_async': False, 'signature': '(self, ws)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_aliqwenstreamasrclient__on_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._on_message', {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1})


def test_behavior_positive_1__0008_aliqwenstreamasrclient__on_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_aliqwenstreamasrclient__on_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_aliqwenstreamasrclient__on_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_aliqwenstreamasrclient__on_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_message', 'is_async': False, 'signature': '(self, ws, message: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_aliqwenstreamasrclient__on_error() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._on_error', {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1})


def test_behavior_positive_1__0009_aliqwenstreamasrclient__on_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_aliqwenstreamasrclient__on_error() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_aliqwenstreamasrclient__on_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_aliqwenstreamasrclient__on_error() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_error', 'is_async': False, 'signature': '(self, ws, error)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_aliqwenstreamasrclient__update_session_mode() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._update_session_mode', {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0010_aliqwenstreamasrclient__update_session_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_aliqwenstreamasrclient__update_session_mode() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_aliqwenstreamasrclient__update_session_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_aliqwenstreamasrclient__update_session_mode() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._update_session_mode', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_aliqwenstreamasrclient__on_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._on_close', {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1})


def test_behavior_positive_1__0011_aliqwenstreamasrclient__on_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_aliqwenstreamasrclient__on_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_aliqwenstreamasrclient__on_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_aliqwenstreamasrclient__on_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._on_close', 'is_async': False, 'signature': '(self, ws, close_status_code, close_msg)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_aliqwenstreamasrclient__process_audio() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._process_audio', {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0012_aliqwenstreamasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_aliqwenstreamasrclient__process_audio() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_aliqwenstreamasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_aliqwenstreamasrclient__process_audio() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._process_audio', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_aliqwenstreamasrclient__send_audio_chunk() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._send_audio_chunk', {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1})


def test_behavior_positive_1__0013_aliqwenstreamasrclient__send_audio_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_aliqwenstreamasrclient__send_audio_chunk() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_aliqwenstreamasrclient__send_audio_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_aliqwenstreamasrclient__send_audio_chunk() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_audio_chunk', 'is_async': False, 'signature': '(self, audio_data: bytes)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_aliqwenstreamasrclient__send_session_finish() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._send_session_finish', {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0014_aliqwenstreamasrclient__send_session_finish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_aliqwenstreamasrclient__send_session_finish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_aliqwenstreamasrclient__send_session_finish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_aliqwenstreamasrclient__send_session_finish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._send_session_finish', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_aliqwenstreamasrclient__close_ws() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._close_ws', {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0015_aliqwenstreamasrclient__close_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_aliqwenstreamasrclient__close_ws() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_aliqwenstreamasrclient__close_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_aliqwenstreamasrclient__close_ws() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._close_ws', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_aliqwenstreamasrclient__join_ws_thread() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._join_ws_thread', {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0016_aliqwenstreamasrclient__join_ws_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_aliqwenstreamasrclient__join_ws_thread() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_aliqwenstreamasrclient__join_ws_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_aliqwenstreamasrclient__join_ws_thread() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._join_ws_thread', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_aliqwenstreamasrclient__extract_asr_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._extract_asr_message', {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1})


def test_behavior_positive_1__0017_aliqwenstreamasrclient__extract_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_aliqwenstreamasrclient__extract_asr_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_aliqwenstreamasrclient__extract_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_aliqwenstreamasrclient__extract_asr_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._extract_asr_message', 'is_async': False, 'signature': '(self, data: Dict[str, Any]) -> AsrOutputMessage', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_aliqwenstreamasrclient__normalize_language() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AliQwenStreamAsrClient._normalize_language', {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0018_aliqwenstreamasrclient__normalize_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_aliqwenstreamasrclient__normalize_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_aliqwenstreamasrclient__normalize_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_aliqwenstreamasrclient__normalize_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AliQwenStreamAsrClient._normalize_language', 'is_async': False, 'signature': '(self, language: Optional[str]) -> str', 'occurrence': 1}, variant=2)
