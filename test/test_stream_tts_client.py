import json
import threading
import time

from src.audio.ali_qwen_stream_tts_client import (
    DEFAULT_QWEN_REALTIME_WS_URL,
    AliQwenStreamTtsClient,
    _build_realtime_url,
    _normalize_realtime_base_url,
    _resolve_realtime_model_for_language,
)
from src.audio.audio_message import TtsInputMessage
from src.common.constants import TTSClientState


class _FakeSocket:
    connected = True


class _FakeWebSocket:
    def __init__(self) -> None:
        self.sock = _FakeSocket()
        self.sent = []

    def send(self, message: str) -> None:
        self.sent.append(json.loads(message))


class _NoOpenStreamTTSClient(AliQwenStreamTtsClient):
    def _open_connection(self):
        self._open_called = True


def _build_client() -> AliQwenStreamTtsClient:
    client = AliQwenStreamTtsClient.__new__(AliQwenStreamTtsClient)
    client._ws = _FakeWebSocket()
    client._thread_lock = threading.Lock()
    client._ready_event = threading.Event()
    client._ready_event.set()
    client._session_updated_event = threading.Event()
    client._session_updated_event.set()
    client._response_done_event = threading.Event()
    client._session_finished_event = threading.Event()
    client.connect_timeout = 0
    client.finish_timeout = 0.01
    client.finish_idle_timeout = 0.01
    client.max_finish_timeout = 0.5
    client.mode = "server_commit"
    client.model = "qwen3-tts-instruct-flash-realtime"
    client.audio_format = "pcm"
    client.sample_rate = 16000
    client._session_started = True
    client._current_emotion = None
    client._current_speed = 1.0
    client._current_volume = 1.0
    client._current_voice = "Cherry"
    client._current_language_type = "Chinese"
    client._first_audio_at = None
    client._last_audio_at = None
    client._send_started_at = None
    client._connection_failed = False
    client._tts_unavailable_logged = False
    client._unsupported_language_voice_logged = False
    client._eos_fired = False
    client._callback_suppressed = False
    client._last_detected_text_language = None
    client._session_restart_in_progress = False
    client.tts_config = {"auto_detect_language": True}
    client.config = client.tts_config
    client.state = TTSClientState.TTS_CLIENT_STATE_RUNNING
    client.emotion = None
    client.speed = 1.0
    client.volume = 1.0
    client.pitch = 1.0
    client.language = "Chinese"
    client._default_voice = "Cherry"
    client._cantonese_voice = "Kiki"
    client.voice = "Cherry"
    return client


def _mark_session_not_started(client: AliQwenStreamTtsClient) -> None:
    client._session_started = False
    client._current_emotion = None
    client._current_speed = None
    client._current_volume = None
    client._current_voice = None


def test_stream_tts_defaults_to_commit_mode() -> None:
    client = _NoOpenStreamTTSClient({"api_key": "test-key"})

    assert client.mode == "commit"


def test_stream_tts_send_msg_handles_missing_language() -> None:
    client = _build_client()

    client._send_msg(TtsInputMessage(text="hello", language=None))

    event_types = [event["type"] for event in client._ws.sent]
    assert event_types == ["input_text_buffer.append"]
    assert client.voice == "Cherry"


def test_stream_tts_commit_mode_commits_text_buffer() -> None:
    client = _build_client()
    client.mode = "commit"

    client._send_msg(TtsInputMessage(text="订单已送达", language=None))

    event_types = [event["type"] for event in client._ws.sent]
    assert event_types == ["input_text_buffer.append", "input_text_buffer.commit"]


def test_stream_tts_cantonese_keeps_supported_voice() -> None:
    client = _build_client()
    _mark_session_not_started(client)

    client._send_msg(TtsInputMessage(text="hello", language="cantonese"))

    event_types = [event["type"] for event in client._ws.sent]
    assert event_types == ["session.update", "input_text_buffer.append"]
    assert client._ws.sent[0]["session"]["voice"] == "Cherry"
    assert client._ws.sent[0]["session"]["language_type"] == "Chinese"
    assert client._ws.sent[0]["session"]["response_format"] == "pcm"
    assert "output_audio_format" not in client._ws.sent[0]["session"]
    assert client.voice == "Cherry"
    assert client._current_voice == "Cherry"


def test_stream_tts_cantonese_session_language_uses_chinese_type() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.language = "Cantonese"

    client._send_msg(TtsInputMessage(text="hello", language=None))

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["voice"] == "Cherry"
    assert client._ws.sent[0]["session"]["language_type"] == "Chinese"


def test_stream_tts_detects_english_text_when_default_language_is_chinese() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.language = "Chinese"

    client._send_msg(
        TtsInputMessage(
            text="The order #W2378156 is delivered and contains 5 items for $342.81.",
            language=None,
        )
    )

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["language_type"] == "English"
    assert client._current_language_type == "English"


def test_stream_tts_keeps_chinese_for_mixed_chinese_text() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.language = "Chinese"

    client._send_msg(TtsInputMessage(text="订单 #W2378156 已送达，包含 5 件商品。", language=None))

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["language_type"] == "Chinese"


def test_stream_tts_auto_language_detects_english_text() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.language = "Auto"

    client._send_msg(TtsInputMessage(text="Your exchange request has been completed successfully.", language=None))

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["language_type"] == "English"


def test_stream_tts_cantonese_flash_realtime_uses_kiki() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.model = "qwen3-tts-flash-realtime"

    client._send_msg(TtsInputMessage(text="hello", language="Cantonese"))

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["voice"] == "Kiki"
    assert client._ws.sent[0]["session"]["language_type"] == "Chinese"
    assert client.voice == "Kiki"
    assert client._current_voice == "Kiki"


def test_stream_tts_cantonese_resolves_flash_realtime_model() -> None:
    assert (
        _resolve_realtime_model_for_language(
            "qwen3-tts-instruct-flash-realtime",
            "Cantonese",
            {},
        )
        == "qwen3-tts-flash-realtime"
    )
    assert (
        _resolve_realtime_model_for_language(
            "qwen3-tts-instruct-flash-realtime",
            "English",
            {},
        )
        == "qwen3-tts-instruct-flash-realtime"
    )


def test_stream_tts_switches_back_to_default_voice() -> None:
    client = _build_client()
    _mark_session_not_started(client)
    client.voice = "Kiki"
    client._current_voice = "Kiki"

    client._send_msg(TtsInputMessage(text="hello", language="Chinese"))

    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["voice"] == "Cherry"


def test_stream_tts_start_session_only_prewarms_websocket() -> None:
    client = _build_client()
    _mark_session_not_started(client)

    client._start_session()

    assert client._ws.sent == []
    assert client._session_started is False


def test_stream_tts_does_not_update_after_session_started() -> None:
    client = _build_client()

    client._send_msg(TtsInputMessage(text="hello", language="cantonese"))

    event_types = [event["type"] for event in client._ws.sent]
    assert event_types == ["input_text_buffer.append"]


def test_stream_tts_restarts_commit_session_for_detected_language_change() -> None:
    client = _build_client()
    client.mode = "commit"
    restart_calls = []

    def restart_session_for_config() -> bool:
        restart_calls.append(True)
        client._session_started = False
        client._current_voice = None
        client._current_language_type = None
        return True

    client._restart_session_for_config = restart_session_for_config
    client._send_msg(TtsInputMessage(text="Order ready.", language=None))

    assert restart_calls == [True]
    assert [event["type"] for event in client._ws.sent] == [
        "session.update",
        "input_text_buffer.append",
        "input_text_buffer.commit",
    ]
    assert client._ws.sent[0]["session"]["language_type"] == "English"


def test_stream_tts_replaces_legacy_http_generation_url() -> None:
    legacy_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

    assert _normalize_realtime_base_url(legacy_url) == DEFAULT_QWEN_REALTIME_WS_URL
    assert (
        _build_realtime_url(_normalize_realtime_base_url(legacy_url), "qwen3-tts-instruct-flash-realtime")
        == "wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-instruct-flash-realtime"
    )


def test_stream_tts_accepts_https_realtime_url_as_wss() -> None:
    assert (
        _normalize_realtime_base_url("https://dashscope.aliyuncs.com/api-ws/v1/realtime")
        == "wss://dashscope.aliyuncs.com/api-ws/v1/realtime"
    )


def test_stream_tts_skips_immediately_after_connection_failure() -> None:
    client = _build_client()
    client._ws = None
    client._ws_thread = None
    client._connection_failed = True
    client.connect_timeout = 0
    client._open_connection = lambda: None

    started_at = time.monotonic()
    client._process_tts_msg(TtsInputMessage(text="hello"))

    assert time.monotonic() - started_at < 0.2
    assert client._tts_unavailable_logged is True


def test_stream_tts_eos_falls_back_after_completion_timeout() -> None:
    client = _build_client()
    callbacks = []
    client.result_callback = callbacks.append

    client._on_eos()

    event_types = [event["type"] for event in client._ws.sent]
    assert event_types == ["session.finish"]
    assert callbacks == ["EOS"]


def test_stream_tts_completion_fires_eos_once() -> None:
    client = _build_client()
    callbacks = []
    client.result_callback = callbacks.append

    client._on_message(client._ws, json.dumps({"type": "response.done"}))
    assert callbacks == []

    client._on_message(client._ws, json.dumps({"type": "session.finished"}))

    assert callbacks == ["EOS"]


def test_stream_tts_eos_waits_while_audio_is_still_arriving() -> None:
    client = _build_client()
    client.finish_timeout = 0.05
    client.finish_idle_timeout = 0.08
    client.max_finish_timeout = 1.0
    callbacks = []
    client.result_callback = callbacks.append

    eos_thread = threading.Thread(target=client._on_eos)
    eos_thread.start()
    time.sleep(0.02)
    client._on_message(client._ws, json.dumps({"type": "response.audio.delta", "delta": "AA=="}))
    time.sleep(0.06)
    client._on_message(client._ws, json.dumps({"type": "response.audio.delta", "delta": "AA=="}))

    assert "EOS" not in callbacks

    eos_thread.join(timeout=1.0)

    assert callbacks[-1] == "EOS"
    assert callbacks.count("EOS") == 1
