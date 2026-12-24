import threading
import time

from src.audio.audio_message import TtsInputMessage
from src.audio.base_tts_client import BaseTTSClient
from src.common import TTS_MESSAGE_FLUSH, TTS_MESSAGE_STOP


class _DummyTTSClient(BaseTTSClient):
    def _process_tts_msg(self, tts_msg: TtsInputMessage):
        pass

    def _open_connection(self):
        pass

    def _close_connection(self):
        pass


def _run_merger_once(client: BaseTTSClient) -> None:
    merger_thread = threading.Thread(target=client._merger_loop)
    merger_thread.start()
    client.text_queue.put(TTS_MESSAGE_STOP)
    merger_thread.join(timeout=1.0)
    assert not merger_thread.is_alive()


def _run_merger_for_stream_chunks(
    client: BaseTTSClient,
    chunks: list[TtsInputMessage],
    *,
    delay: float = 0.08,
) -> list[str]:
    merger_thread = threading.Thread(target=client._merger_loop)
    merger_thread.start()
    for chunk in chunks:
        client.text_queue.put(chunk)
        time.sleep(delay)
    time.sleep(0.3)
    client.text_queue.put(TTS_MESSAGE_STOP)
    merger_thread.join(timeout=1.0)
    assert not merger_thread.is_alive()

    texts: list[str] = []
    while not client.sentence_queue.empty():
        message = client.sentence_queue.get(timeout=0.2)
        if isinstance(message, TtsInputMessage):
            texts.append(message.text)
    return texts


def test_tts_merger_strips_markdown_after_stream_chunks() -> None:
    client = _DummyTTSClient({}, None)
    client.text_queue.put(TtsInputMessage(text="**Climate", language="English"))
    client.text_queue.put(TtsInputMessage(text=":** Four distinct seasons.", language="English"))

    _run_merger_once(client)

    message = client.sentence_queue.get(timeout=0.2)
    assert isinstance(message, TtsInputMessage)
    assert message.text == "Climate: Four distinct seasons."
    assert "**" not in message.text


def test_tts_merger_strips_numbered_markdown_after_stream_chunks() -> None:
    client = _DummyTTSClient({}, None)
    client.text_queue.put(TtsInputMessage(text="7. **Key Land", language="English"))
    client.text_queue.put(TtsInputMessage(text="marks** ***National Stadium:** Legacy sites.", language="English"))

    _run_merger_once(client)

    message = client.sentence_queue.get(timeout=0.2)
    assert isinstance(message, TtsInputMessage)
    assert message.text == "Key Landmarks National Stadium: Legacy sites."
    assert "**" not in message.text
    assert not message.text.startswith("7.")


def test_tts_merger_preserves_spaces_between_english_stream_chunks() -> None:
    client = _DummyTTSClient({}, None)
    client.text_queue.put(TtsInputMessage(text="I", language="English"))
    client.text_queue.put(TtsInputMessage(text="do not have access", language="English"))
    client.text_queue.put(TtsInputMessage(text="to real-time weather", language="English"))
    client.text_queue.put(TtsInputMessage(text="data.", language="English"))

    _run_merger_once(client)

    message = client.sentence_queue.get(timeout=0.2)
    assert isinstance(message, TtsInputMessage)
    assert message.text == "I do not have access to real-time weather data."


def test_tts_merger_phrase_flush_splits_english_stream_chunks() -> None:
    client = _DummyTTSClient({"phrase_flush": True}, None)

    texts = _run_merger_for_stream_chunks(
        client,
        [
            TtsInputMessage(text="Let", language="English"),
            TtsInputMessage(text=" me check what options", language="English"),
            TtsInputMessage(text=" are available for the", language="English"),
            TtsInputMessage(text=" mechanical keyboard.", language="English"),
        ],
    )

    assert texts[:2] == [
        "Let me check what options",
        "are available for the mechanical keyboard.",
    ]


def test_tts_merger_flush_control_pushes_pending_phrase() -> None:
    client = _DummyTTSClient({"phrase_flush": True}, None)
    merger_thread = threading.Thread(target=client._merger_loop)
    merger_thread.start()

    client.text_queue.put(TtsInputMessage(text="Let me pull up the details for that order", language="English"))
    client.text_queue.put(TTS_MESSAGE_FLUSH)
    client.text_queue.put(TTS_MESSAGE_STOP)
    merger_thread.join(timeout=1.0)

    assert not merger_thread.is_alive()
    texts = []
    while not client.sentence_queue.empty():
        message = client.sentence_queue.get(timeout=0.2)
        if isinstance(message, TtsInputMessage):
            texts.append(message.text)
    assert texts == ["Let me pull up the details", "for that order"]


def test_tts_merger_treats_numeric_period_as_sentence_end() -> None:
    client = _DummyTTSClient({"phrase_flush": True}, None)
    client.text_queue.put(TtsInputMessage(text="Got it, so the order number is #W2", language="English"))
    client.text_queue.put(TtsInputMessage(text="378156.", language="English"))

    _run_merger_once(client)

    texts = []
    while not client.sentence_queue.empty():
        message = client.sentence_queue.get(timeout=0.2)
        if isinstance(message, TtsInputMessage):
            texts.append(message.text)
    assert texts == ["Got it,", "so the order number is #W2 378156."]


def test_tts_merger_phrase_flush_handles_chinese_stream_chunks() -> None:
    client = _DummyTTSClient({"phrase_flush": True}, None)

    texts = _run_merger_for_stream_chunks(
        client,
        [
            TtsInputMessage(text="我来帮你查一下", language="Chinese"),
            TtsInputMessage(text="机械键盘有哪些可选项", language="Chinese"),
            TtsInputMessage(text="，稍等一下。", language="Chinese"),
        ],
    )

    assert texts == [
        "我来帮你查一下机械键盘有哪些",
        "可选项，",
        "稍等一下。",
    ]


def test_language_for_text_detects_english_when_default_language_is_chinese() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"

    language = client._language_for_text(
        None,
        "The order #W2378156 is delivered and contains 5 items for $342.81.",
    )

    assert language == "English"


def test_language_for_text_keeps_chinese_for_mixed_chinese_text() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"

    language = client._language_for_text(None, "订单 #W2378156 已送达，包含 5 件商品。")

    assert language == "Chinese"


def test_language_for_text_auto_detects_english_text() -> None:
    client = _DummyTTSClient({"language": "Auto"}, None)
    client.language = "Auto"

    language = client._language_for_text(
        None,
        "Your exchange request has been completed successfully.",
    )

    assert language == "English"


def test_language_for_text_detects_short_english_sentence() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"

    assert client._language_for_text(None, "Hello.") == "English"
    assert client._language_for_text(None, "One moment.") == "English"


def test_language_for_text_normalizes_fullwidth_latin_text() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"

    assert client._language_for_text(None, "Ｈｅｌｌｏ.") == "English"


def test_language_for_text_switches_from_english_to_chinese() -> None:
    client = _DummyTTSClient({"language": "English"}, None)
    client.language = "English"

    assert client._language_for_text(None, "订单已经送达。") == "Chinese"


def test_language_for_text_inherits_language_for_numeric_fragments() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"

    assert client._language_for_text(None, "Order ready.") == "English"
    assert client._language_for_text(None, "#W2378156") == "English"
    assert client._language_for_text(None, "$342.81") == "English"


def test_language_for_text_resets_inherited_language_between_responses() -> None:
    client = _DummyTTSClient({"language": "Chinese"}, None)
    client.language = "Chinese"
    client._language_for_text(None, "Order ready.")

    client._reset_detected_text_language()

    assert client._language_for_text(None, "#W2378156") == "Chinese"


def test_language_for_text_can_disable_content_override() -> None:
    client = _DummyTTSClient(
        {"language": "Chinese", "auto_detect_language": False},
        None,
    )
    client.language = "Chinese"

    assert client._language_for_text(None, "Order ready.") == "Chinese"
