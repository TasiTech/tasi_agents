from __future__ import annotations

import queue

from src.apps.interactive_app import InteractiveApp
from src.common import AppState
from src.common.constants import EOS
from src.common.constants import ResponseMessageType
from src.common.messages import ChunkMessage


def test_interactive_response_exits_when_app_is_closed() -> None:
    app = object.__new__(InteractiveApp)
    app.response_queue = queue.Queue()
    app.timeout = 0.001
    app.state = AppState.APP_STATE_CLOSE

    assert list(app.response()) == []


def test_interactive_close_wakes_response_queue(monkeypatch) -> None:
    app = object.__new__(InteractiveApp)
    app.response_queue = queue.Queue()
    app.timeout = 0.001
    app.state = AppState.APP_STATE_RUNNING
    app.listener_thread = None
    app.asr = None
    app.tts = None

    monkeypatch.setattr("src.apps.base_app.AudioClientFactory.release_asr_client", lambda client: None)
    monkeypatch.setattr("src.apps.base_app.AudioClientFactory.release_tts_client", lambda client: None)

    app.close()

    assert app.state == AppState.APP_STATE_CLOSE
    assert app.response_queue.get_nowait() == EOS


def test_interactive_generate_returns_error_chunk() -> None:
    class FailingAgent:
        name = "failing_agent"

        def generate(self, **kwargs):
            raise RuntimeError("LLM request failed with status 429: upstream busy")

    app = object.__new__(InteractiveApp)
    app.response_queue = queue.Queue()
    app.state = AppState.APP_STATE_RUNNING
    app.response_type = ResponseMessageType.MESSAGE_TYPE_TEXT.value
    app.user_id = "u1"
    app.session = "s1"
    app.agent = FailingAgent()
    app.history = []
    app.tts = None

    app.generate("hello")

    response = app.response_queue.get_nowait()
    assert response.chunk_message.chunk_type == "final_chunk"
    assert response.chunk_message.data_type == "text"
    assert "status 429" in response.chunk_message.content
    assert app.response_queue.get_nowait() == EOS


def test_interactive_generate_only_synthesizes_text_final_chunks(monkeypatch) -> None:
    class CapturingTts:
        def __init__(self):
            self.messages = []
            self.running = True

        def is_running(self):
            return self.running

        def start(self):
            self.running = True

        def synthesize(self, messages):
            self.messages.extend(messages)

    class Agent:
        name = "agent"

        def generate(self, **kwargs):
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content="answer", time="t1", agent_name="agent")
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="followup_questions",
                content='["more?"]',
                time="t2",
                agent_name="agent",
            )

    monkeypatch.setattr("src.apps.interactive_app.append_session_message", lambda **kwargs: None)

    tts = CapturingTts()
    app = object.__new__(InteractiveApp)
    app.response_queue = queue.Queue()
    app.state = AppState.APP_STATE_RUNNING
    app.response_type = ResponseMessageType.MESSAGE_TYPE_MIXED.value
    app.user_id = "u1"
    app.session = "s1"
    app.agent = Agent()
    app.history = []
    app.tts = tts
    app._tts_input_message = lambda text, emotion=None: type("Msg", (), {"text": text})()

    app.generate("hello")

    synthesized_texts = [getattr(message, "text", message) for message in tts.messages if message != EOS]
    assert synthesized_texts == ["answer"]


def test_interactive_generate_tts_filters_split_citation_markers(monkeypatch) -> None:
    class CapturingTts:
        def __init__(self):
            self.messages = []

        def is_running(self):
            return True

        def synthesize(self, messages):
            self.messages.extend(messages)

    class Agent:
        name = "agent"

        def generate(self, **kwargs):
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content="answer[^", time="t1", agent_name="agent")
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content="cite_1] done", time="t2", agent_name="agent")

    monkeypatch.setattr("src.apps.interactive_app.append_session_message", lambda **kwargs: None)

    tts = CapturingTts()
    app = object.__new__(InteractiveApp)
    app.response_queue = queue.Queue()
    app.state = AppState.APP_STATE_RUNNING
    app.response_type = ResponseMessageType.MESSAGE_TYPE_MIXED.value
    app.user_id = "u1"
    app.session = "s1"
    app.agent = Agent()
    app.history = []
    app.tts = tts
    app._tts_input_message = lambda text, emotion=None: type("Msg", (), {"text": text})()

    app.generate("hello")

    synthesized_texts = [getattr(message, "text", message) for message in tts.messages if message != EOS]
    assert "".join(synthesized_texts) == "answerdone"
    assert "cite" not in "".join(synthesized_texts)
    assert "[" not in "".join(synthesized_texts)
    assert "]" not in "".join(synthesized_texts)
