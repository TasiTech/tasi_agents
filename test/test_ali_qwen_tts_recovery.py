import threading
from types import SimpleNamespace
from unittest.mock import Mock

from src.audio.ali_qwen_stream_tts_client import AliQwenStreamTtsClient
from src.audio.audio_message import TtsInputMessage


def bare_client():
    c = AliQwenStreamTtsClient.__new__(AliQwenStreamTtsClient)
    for name in ('_ready_event', '_session_updated_event', '_response_done_event', '_session_finished_event'):
        setattr(c, name, threading.Event())
    c._ready_event.set()
    c._connection_failed = False
    c._session_started = False
    c._ws = SimpleNamespace(sock=SimpleNamespace(connected=True), send=Mock())
    c.connect_timeout = 0.01
    c.model = 'qwen3-tts-instruct-flash-realtime'
    c.mode = 'commit'
    c.audio_format = 'pcm'
    c.sample_rate = 16000
    c.voice = 'Cherry'
    c.speed = 1.0
    c.volume = 70
    c.pitch = 1.0
    c.rate_limit_cooldown = 60
    c._model_unavailable = False
    c.base_url = "wss://example.test/realtime"
    c._retry_not_before = 0
    return c


def test_disconnect_during_session_update_is_not_success():
    c = bare_client()
    c._ws.send.side_effect = lambda _: c._mark_connection_failed()
    c._update_session_emotion('neutral')
    assert not c._session_started
    assert c._connection_failed


def test_update_timeout_does_not_confirm_session():
    c = bare_client()
    c._update_session_emotion('neutral')
    assert not c._session_started
    assert c._connection_failed


def test_rate_limit_prevents_immediate_reconnect():
    c = bare_client()
    c._open_connection = Mock()
    c._record_rate_limit('Requests rate limit exceeded, please try again later.')
    assert not c._ensure_connection_ready()
    c._open_connection.assert_not_called()


def test_disconnect_after_update_does_not_append_text():
    c = bare_client()
    c.emotion = 'neutral'
    c.language = 'Chinese'
    c._language_for_text = Mock(return_value='Chinese')
    c._voice_for_language = Mock(return_value='Cherry')
    c._language_type_for_session = Mock(return_value='Chinese')
    c._current_emotion = c._current_speed = c._current_volume = None
    c._update_session_emotion = Mock(side_effect=lambda *args: c._mark_connection_failed())
    c._send_msg(TtsInputMessage(text='hello'))
    c._ws.send.assert_not_called()



def test_model_not_exist_stops_reconnect_loop():
    c = bare_client()
    c._open_connection = Mock()
    c._record_rate_limit('Model not exist.')
    assert c._model_unavailable
    assert not c._ensure_connection_ready()
    c._open_connection.assert_not_called()
