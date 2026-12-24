import json
import threading
import time

from src.audio.ali_qwen_stream_asr_client import AliQwenStreamAsrClient


class _AliveThread:
    def is_alive(self) -> bool:
        return True


class _ConnectedSock:
    connected = True


class _FakeWs:
    sock = _ConnectedSock()

    def __init__(self) -> None:
        self.sent = []

    def send(self, text: str) -> None:
        self.sent.append(json.loads(text))


def test_qwen_stream_asr_splits_large_audio_payload() -> None:
    client = object.__new__(AliQwenStreamAsrClient)
    client.max_audio_chunk_size = 10
    chunks = []
    client._send_audio_chunk = chunks.append

    client._process_audio(b"1234567890abcdef")

    assert chunks == [b"1234567890", b"abcdef"]


def test_qwen_stream_asr_extracts_partial_text_event() -> None:
    client = object.__new__(AliQwenStreamAsrClient)

    message = client._extract_asr_message(
        {
            "type": "conversation.item.input_audio_transcription.text",
            "text": "hello ",
            "stash": "world",
            "language": "en",
            "emotion": "neutral",
        }
    )

    assert message.text == "hello world"
    assert message.language == "en"
    assert message.emotion == "neutral"
    assert message.result_type == "partial"


def test_qwen_stream_asr_extracts_completed_event() -> None:
    client = object.__new__(AliQwenStreamAsrClient)

    message = client._extract_asr_message(
        {
            "type": "conversation.item.input_audio_transcription.completed",
            "transcript": "final words",
            "language": "en",
            "emotion": "happy",
        }
    )

    assert message.text == "final words"
    assert message.language == "en"
    assert message.emotion == "happy"
    assert message.result_type == "final"


def test_qwen_stream_asr_reuses_created_session_without_clearing_ready_event() -> None:
    client = object.__new__(AliQwenStreamAsrClient)
    client._thread_lock = threading.Lock()
    client._ready_event = threading.Event()
    client._ws_thread = _AliveThread()
    client._session_created = True

    client._open_connection()

    assert client._ready_event.is_set()


def test_qwen_stream_asr_session_update_times_out_and_continues_without_ack() -> None:
    client = object.__new__(AliQwenStreamAsrClient)
    client._ws = _FakeWs()
    client._session_updated_event = threading.Event()
    client.language = "auto"
    client.audio_format = "pcm"
    client.sample_rate = 16000
    client.enable_server_vad = True
    client.vad_threshold = 0.2
    client.vad_silence_ms = 100
    client.vad_prefix_padding_ms = 0
    client.connect_timeout = 0.01

    started_at = time.monotonic()
    client._update_session_mode()

    assert time.monotonic() - started_at < 0.2
    assert client._session_started is True
    assert client._ws.sent[0]["type"] == "session.update"
    assert client._ws.sent[0]["session"]["turn_detection"]["type"] == "server_vad"
