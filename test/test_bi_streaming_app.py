from queue import Queue
from types import SimpleNamespace

from src.apps.bi_streaming_app import BiStreamingApp
from src.audio.audio_message import AsrOutputMessage
from src.common.messages import ChunkMessage


class _DummyTts:
    def __init__(self, running: bool = True) -> None:
        self._running = running
        self.stop_called = 0
        self.start_called = 0
        self.synthesized = []

    def is_running(self) -> bool:
        return self._running

    def start(self) -> None:
        self.start_called += 1
        self._running = True

    def stop(self) -> None:
        self.stop_called += 1
        self._running = False

    def synthesize(self, messages) -> None:
        self.synthesized.extend(messages)


def _build_test_app(*, generating: bool, tts_running: bool) -> BiStreamingApp:
    app = BiStreamingApp.__new__(BiStreamingApp)
    app.generating = generating
    app.timeout = 0.01
    app.tts = _DummyTts(running=tts_running)
    app.asr = None
    app.response_queue = Queue()
    app.asr_text_queue = Queue()
    app._turn_lock = __import__("threading").Lock()
    app._current_turn_id = 0
    app._active_tts_client_id = 1
    app._tts_client_id_counter = 1
    app.user_id = "u"
    app.session = "s"
    app.language = "Chinese"
    app.agent = SimpleNamespace(name="agent")
    app._last_accepted_asr_text = ""
    app._last_accepted_asr_time = 0.0
    app._tts_response_active = False
    app._release_asr_client = lambda client: None
    app._release_tts_client = lambda client: None
    app._get_tts_client = lambda *args, **kwargs: _DummyTts(running=False)
    return app


def test_should_interrupt_ignores_filler_with_punctuation() -> None:
    message = AsrOutputMessage(result_type="final", text="嗯。")

    assert BiStreamingApp.should_interrupt(message) is False


def test_should_interrupt_ignores_acknowledgement() -> None:
    message = AsrOutputMessage(result_type="final", text="好的。")

    assert BiStreamingApp.should_interrupt(message) is False


def test_should_interrupt_rejects_fragment_without_complete_intent() -> None:
    message = AsrOutputMessage(result_type="final", text="今天")

    assert BiStreamingApp.should_interrupt(message) is False


def test_should_interrupt_rejects_city_fragment_without_intent() -> None:
    message = AsrOutputMessage(result_type="final", text="上海")

    assert BiStreamingApp.should_interrupt(message) is False


def test_should_interrupt_allows_command_request() -> None:
    message = AsrOutputMessage(result_type="final", text="别说了")

    assert BiStreamingApp.should_interrupt(message) is True


def test_should_interrupt_allows_question_request() -> None:
    message = AsrOutputMessage(result_type="final", text="今天天气怎么样")

    assert BiStreamingApp.should_interrupt(message) is True


def test_should_interrupt_allows_imperative_request() -> None:
    message = AsrOutputMessage(result_type="final", text="讲个笑话")

    assert BiStreamingApp.should_interrupt(message) is True


def test_should_interrupt_allows_complete_intent_statement() -> None:
    message = AsrOutputMessage(result_type="final", text="我要去上海")

    assert BiStreamingApp.should_interrupt(message) is True


def test_on_asr_message_ignores_duplicate_final_within_dedup_window() -> None:
    app = _build_test_app(generating=True, tts_running=True)

    message = AsrOutputMessage(result_type="final", text="今天天气怎么样")
    app.on_asr_message(message)
    first_queue_size = app.response_queue.qsize()
    first_asr_size = app.asr_text_queue.qsize()

    app.generating = True
    app.tts = _DummyTts(running=True)
    app.on_asr_message(message)

    assert app.response_queue.qsize() == first_queue_size
    assert app.asr_text_queue.qsize() == first_asr_size


def test_on_asr_message_idle_state_does_not_emit_stop_play_event() -> None:
    app = _build_test_app(generating=False, tts_running=False)

    message = AsrOutputMessage(result_type="final", text="今天天气怎么样")
    app.on_asr_message(message)

    assert app.tts.stop_called == 0
    queued = []
    while not app.response_queue.empty():
        queued.append(app.response_queue.get_nowait())
    assert len(queued) == 1
    assert queued[0].chunk_message.data_type == "text"
    assert app.asr_text_queue.get_nowait()[1] == "今天天气怎么样"


def test_on_asr_message_interrupt_clears_stale_response_queue() -> None:
    app = _build_test_app(generating=True, tts_running=True)
    app.response_queue.put("stale audio")

    message = AsrOutputMessage(result_type="final", text="介绍一下上海")
    app.on_asr_message(message)

    queued = []
    while not app.response_queue.empty():
        queued.append(app.response_queue.get_nowait())
    assert all(item != "stale audio" for item in queued)
    assert [item.chunk_message.content for item in queued] == ["介绍一下上海", "STOP_PLAY"]
    assert app.asr_text_queue.get_nowait() == (1, "介绍一下上海")


def test_on_tts_message_ignores_stale_client_callback() -> None:
    app = _build_test_app(generating=False, tts_running=True)
    app._active_tts_client_id = 2

    app.on_tts_message(b"old-audio", client_id=1)
    assert app.response_queue.empty()

    app.on_tts_message(b"new-audio", client_id=2)
    assert app.response_queue.qsize() == 1


def test_generate_streams_response_without_persisting_assistant(monkeypatch) -> None:
    persisted = []
    monkeypatch.setattr("src.apps.bi_streaming_app.append_session_message", lambda **kwargs: persisted.append(kwargs))
    app = _build_test_app(generating=False, tts_running=True)
    app.history = []
    app._current_turn_id = 1
    app.asr_text_queue.put((1, "hello"))

    chunks = [
        ChunkMessage(chunk_type="final_chunk", data_type="text", content="part one", time="t1", agent_name="agent"),
        ChunkMessage(chunk_type="final_chunk", data_type="text", content="part two", time="t2", agent_name="agent"),
    ]
    app.agent = SimpleNamespace(name="agent", generate=lambda **kwargs: iter(chunks))

    app.generate()

    assert [(item["role"], item["content"]) for item in persisted] == [("user", "hello")]
    queued = [app.response_queue.get_nowait().chunk_message.content for _ in range(app.response_queue.qsize())]
    assert queued == ["part one", "part two"]


def test_generate_only_synthesizes_text_final_chunks(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.bi_streaming_app.append_session_message", lambda **kwargs: None)
    app = _build_test_app(generating=False, tts_running=True)
    app.history = []
    app._current_turn_id = 1
    app.asr_text_queue.put((1, "hello"))

    chunks = [
        ChunkMessage(chunk_type="final_chunk", data_type="text", content="answer", time="t1", agent_name="agent"),
        ChunkMessage(chunk_type="final_chunk", data_type="followup_questions", content='["more?"]', time="t2", agent_name="agent"),
    ]
    app.agent = SimpleNamespace(name="agent", generate=lambda **kwargs: iter(chunks))

    app.generate()

    synthesized = getattr(app.tts, "synthesized", [])
    assert len(synthesized) == 1
    assert getattr(synthesized[0], "text", synthesized[0]) == "answer"


def test_generate_tts_filters_split_citation_markers(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.bi_streaming_app.append_session_message", lambda **kwargs: None)
    app = _build_test_app(generating=False, tts_running=True)
    app.history = []
    app._current_turn_id = 1
    app.asr_text_queue.put((1, "hello"))

    chunks = [
        ChunkMessage(chunk_type="final_chunk", data_type="text", content="answer[^", time="t1", agent_name="agent"),
        ChunkMessage(chunk_type="final_chunk", data_type="text", content="cite_1] done", time="t2", agent_name="agent"),
    ]
    app.agent = SimpleNamespace(name="agent", generate=lambda **kwargs: iter(chunks))

    app.generate()

    texts = [getattr(message, "text", message) for message in getattr(app.tts, "synthesized", [])]
    assert "".join(texts) == "answerdone"
    assert "cite" not in "".join(texts)
    assert "[" not in "".join(texts)
    assert "]" not in "".join(texts)
