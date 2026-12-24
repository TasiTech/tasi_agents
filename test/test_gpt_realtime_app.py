import asyncio
import base64
import json
import queue
import time
from types import SimpleNamespace

import pytest
from starlette.websockets import WebSocketState

from src.agent.live_model import LiveModel
from src.agent.providers.llm.response import ProviderChoice, ProviderFunction, ProviderResponse, ProviderToolCall
from src.apps.gpt_realtime_app import GptRealtimeApp
from src.common import g_config
from src.common.constants import EOS, TTS_MESSAGE_FLUSH
from src.common.messages import ChunkMessage


class _FakeWs:
    application_state = WebSocketState.CONNECTED

    def __init__(self) -> None:
        self.sent = []

    async def send_text(self, text: str) -> None:
        self.sent.append(json.loads(text))


class _RunWs(_FakeWs):
    def __init__(self, messages) -> None:
        super().__init__()
        self._messages = list(messages)

    async def receive(self):
        if self._messages:
            return self._messages.pop(0)
        await asyncio.sleep(0.05)
        return {"type": "websocket.disconnect"}


class _FakeAgent:
    name = "travel_agent"

    def generate(self, query, history=None):
        assert query == "hello"
        yield ChunkMessage(
            chunk_type="intermediate_chunk",
            data_type="text",
            content="hi ",
            time="now",
            agent_name=self.name,
        )
        yield ChunkMessage(
            chunk_type="final_chunk",
            data_type="text",
            content="there",
            time="now",
            agent_name=self.name,
        )


class _FakeRealtimeToolAgent:
    name = "live_model"

    def __init__(self) -> None:
        self.tools = []
        self.tool_choice = None
        self.outputs = []

    def set_realtime_tools(self, tools, tool_choice="auto"):
        self.tools = tools
        self.tool_choice = tool_choice

    def add_function_call_output(self, call_id, output):
        if call_id != "call_1":
            return False
        self.outputs.append(output)
        return True

    def has_pending_realtime_tool_output(self):
        return bool(self.outputs)

    def generate(self, query, history=None):
        if self.outputs:
            output = self.outputs.pop(0)
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=f"status: {output}",
                time="now",
                agent_name=self.name,
            )
            return
        yield ChunkMessage(
            chunk_type="intermediate_chunk",
            data_type="realtime_function_call",
            content={
                "id": "call_1",
                "type": "function",
                "function": {"name": "get_order_status", "arguments": "{\"order_id\":\"A-1001\"}"},
            },
            time="now",
            agent_name=self.name,
        )


class _FakeAgentsManager:
    loaded = []

    def __init__(self, user_id=None) -> None:
        self.user_id = user_id

    def load_agent(self, agent_name, user_id, session_id, args):
        self.loaded.append((agent_name, user_id, session_id, args))
        return _FakeAgent()


class _FakeStreamingTts:
    audio_format = "pcm"
    sample_rate = 16000
    config = {"format": "pcm", "sample_rate": 16000}

    def __init__(self, callback) -> None:
        self.result_callback = callback
        self.texts = []
        self.started = False

    def is_running(self):
        return self.started

    def start(self):
        self.started = True

    def synthesize(self, messages):
        for message in messages:
            if message == EOS:
                self.result_callback(EOS)
            elif message == TTS_MESSAGE_FLUSH:
                continue
            else:
                self.texts.append(message.text)
                self.result_callback(b"\x00\x00" * 1600)

    def stop(self):
        self.started = False


@pytest.fixture(autouse=True)
def _disable_realtime_session_event_persistence(monkeypatch):
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_event", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_system_prompt_history", lambda **kwargs: None)
    monkeypatch.setitem(
        g_config,
        "tts",
        {**dict(g_config.get("tts") or {}), "record_audio": False},
    )


def test_gpt_realtime_text_response_events(monkeypatch) -> None:
    _FakeAgentsManager.loaded = []
    persisted_messages = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: persisted_messages.append(kwargs))
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app._send_session_created()
        await app._handle_session_update(
            {"type": "session.update", "session": {"output_modalities": ["text"], "model": "travel_agent"}}
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["text"]}})
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert event_types[:4] == [
        "session.created",
        "session.updated",
        "conversation.item.added",
        "conversation.item.done",
    ]
    assert "response.output_text.delta" in event_types
    assert event_types[-2:] == ["response.done", "rate_limits.updated"]
    done = next(event for event in sent if event["type"] == "response.done")
    assert done["response"]["output"][0]["content"][0]["text"] == "hi there"
    assistant_record = next(message for message in persisted_messages if message["role"] == "assistant")
    assert assistant_record["started_at"] == "now"
    assert assistant_record["completed_at"]
    assert _FakeAgentsManager.loaded[0][0] == "travel_agent"
    assert _FakeAgentsManager.loaded[0][3]["_disable_memory"] is True


def test_gpt_realtime_persists_user_message_once_per_input_key(monkeypatch) -> None:
    persisted_messages = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: persisted_messages.append(kwargs))

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
    app._last_resolved_user_input_key = ("item", "item_1")

    app._persist_user_message_once("hello")
    app._persist_user_message_once("hello")

    assert len(persisted_messages) == 1
    assert persisted_messages[0]["content"] == "hello"
    assert persisted_messages[0]["extra"]["inputKey"] == "item:item_1"


def test_gpt_realtime_persists_asr_user_message_audio_times(monkeypatch) -> None:
    persisted_messages = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: persisted_messages.append(kwargs))

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
    app._last_resolved_user_input_key = ("asr_turn", "2")
    app._user_input_times_by_key[("asr_turn", "2")] = {
        "startedAt": "2026-08-02T19:00:28.937",
        "completedAt": "2026-08-02T19:00:53.228",
        "audioMs": 19440.0,
        "audioChunks": 972,
    }

    app._persist_user_message_once("Yeah, it's number W two three seven eight one five six.")

    assert persisted_messages[0]["started_at"] == "2026-08-02T19:00:28.937"
    assert persisted_messages[0]["completed_at"] == "2026-08-02T19:00:53.228"
    assert persisted_messages[0]["extra"] == {
        "inputKey": "asr_turn:2",
        "audioStartedAt": "2026-08-02T19:00:28.937",
        "audioEndedAt": "2026-08-02T19:00:53.228",
        "audioMs": 19440.0,
        "audioChunks": 972,
    }


def test_gpt_realtime_run_uses_response_loop(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    async def scenario():
        ws = _RunWs(
            [
                {
                    "text": json.dumps(
                        {
                            "type": "session.update",
                            "session": {"output_modalities": ["text"], "model": "travel_agent"},
                        }
                    )
                }
            ]
        )
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app.run()
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert event_types[:2] == ["session.created", "session.updated"]


def test_gpt_realtime_model_reload_disables_agent_memory(monkeypatch) -> None:
    _FakeAgentsManager.loaded = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app._handle_session_update(
            {"type": "session.update", "session": {"model": "live_model", "modalities": ["text"]}}
        )
        return _FakeAgentsManager.loaded

    loaded = asyncio.run(scenario())

    assert loaded[0][3]["_disable_memory"] is True
    assert loaded[1][0] == "live_model"
    assert loaded[1][3]["_disable_memory"] is True


def test_gpt_realtime_audio_response_sends_transcript_events(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        fake_tts = _FakeStreamingTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._handle_session_update(
            {"type": "session.update", "session": {"output_modalities": ["audio"], "model": "travel_agent"}}
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["audio"]}})
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert "response.output_audio_transcript.delta" in event_types
    assert "response.output_audio_transcript.done" in event_types
    assert "response.output_audio.done" in event_types


def test_gpt_realtime_streams_tts_before_transcript_done(monkeypatch) -> None:
    class SlowAudioAgent:
        name = "travel_agent"

        def generate(self, query, history=None):
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content="first sentence. ",
                time="now",
                agent_name=self.name,
            )
            time.sleep(0.05)
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content="second sentence.",
                time="now",
                agent_name=self.name,
            )

    class FakeAgentsManager:
        def __init__(self, user_id=None) -> None:
            self.user_id = user_id

        def load_agent(self, agent_name, user_id, session_id, args):
            return SlowAudioAgent()

    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        fake_tts = _FakeStreamingTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._handle_session_update(
            {"type": "session.update", "session": {"output_modalities": ["audio"], "model": "travel_agent"}}
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["audio"]}})
        return ws.sent, fake_tts.texts

    sent, texts = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert texts == ["first sentence.", "second sentence."]
    assert event_types.index("response.output_audio.delta") < event_types.index("response.output_audio_transcript.done")


def test_gpt_realtime_streaming_tts_filters_split_citation_markers(monkeypatch) -> None:
    class CitationAgent:
        name = "travel_agent"

        def generate(self, query, history=None):
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content="answer[^",
                time="now",
                agent_name=self.name,
            )
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content="cite_1] done",
                time="now",
                agent_name=self.name,
            )

    class FakeAgentsManager:
        def __init__(self, user_id=None) -> None:
            self.user_id = user_id

        def load_agent(self, agent_name, user_id, session_id, args):
            return CitationAgent()

    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        fake_tts = _FakeStreamingTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._handle_session_update(
            {"type": "session.update", "session": {"output_modalities": ["audio"], "model": "travel_agent"}}
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["audio"]}})
        return fake_tts.texts

    texts = asyncio.run(scenario())
    spoken = "".join(texts)

    assert spoken == "answerdone"
    assert "cite" not in spoken
    assert "[" not in spoken
    assert "]" not in spoken


def test_gpt_realtime_server_vad_streams_audio_without_local_vad(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    streamed = []
    monkeypatch.setattr(GptRealtimeApp, "_stream_audio_to_asr", lambda self, audio: streamed.append(audio))
    monkeypatch.setattr(GptRealtimeApp, "_ensure_asr_client", lambda self: None)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "output_modalities": ["audio"],
                    "audio": {
                        "input": {
                            "format": {"type": "audio/pcmu"},
                            "turn_detection": {"type": "server_vad", "silence_duration_ms": 500},
                        }
                    },
                },
            }
        )
        speech = base64.b64encode(b"\x00" * 800).decode("utf-8")
        silence = base64.b64encode(b"\x7f" * 4000).decode("utf-8")
        await app._handle_input_audio_append({"type": "input_audio_buffer.append", "audio": speech})
        await app._handle_input_audio_append(
            {"type": "input_audio_buffer.append", "audio": silence}
        )
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert [len(chunk) for chunk in streamed] == [800, 4000]
    assert "input_audio_buffer.speech_started" not in event_types
    assert "input_audio_buffer.speech_stopped" not in event_types
    assert "input_audio_buffer.committed" not in event_types
    assert "response.created" not in event_types


def test_gpt_realtime_server_vad_accepts_top_level_turn_detection(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    streamed = []
    monkeypatch.setattr(GptRealtimeApp, "_stream_audio_to_asr", lambda self, audio: streamed.append(audio))
    monkeypatch.setattr(GptRealtimeApp, "_ensure_asr_client", lambda self: None)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "modalities": ["audio"],
                    "input_audio_format": "audio/pcmu",
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 500},
                },
            }
        )
        speech = base64.b64encode(b"\x00" * 800).decode("utf-8")
        silence = base64.b64encode(b"\xff" * 4000).decode("utf-8")
        await app._handle_input_audio_append({"type": "input_audio_buffer.append", "audio": speech})
        await app._handle_input_audio_append({"type": "input_audio_buffer.append", "audio": silence})
        return app, ws.sent

    app, sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert app._server_vad_enabled is True
    assert [len(chunk) for chunk in streamed] == [800, 4000]
    assert "input_audio_buffer.speech_started" not in event_types
    assert "input_audio_buffer.speech_stopped" not in event_types
    assert "input_audio_buffer.committed" not in event_types


def test_gpt_realtime_session_update_replies_when_asr_prewarm_times_out(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setitem(g_config, "asr", {"connect_timeout": 0.01})

    async def slow_to_thread(func, *args, **kwargs):
        await asyncio.sleep(2.0)

    monkeypatch.setattr("src.apps.gpt_realtime_app.asyncio.to_thread", slow_to_thread)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        started_at = time.monotonic()
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "modalities": ["audio"],
                    "input_audio_format": "audio/pcmu",
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 500},
                },
            }
        )
        return time.monotonic() - started_at, ws.sent

    elapsed, sent = asyncio.run(scenario())

    assert elapsed < 1.15
    assert sent[-1]["type"] == "session.updated"


def test_gpt_realtime_qwen_server_vad_final_transcript_triggers_response(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def fake_response_create(self, event):
        text = await self._resolve_pending_text()
        await self._send({"type": "response.created", "response": {"id": "resp_1", "text": text}})

    monkeypatch.setattr(GptRealtimeApp, "_handle_response_create", fake_response_create)
    monkeypatch.setattr(GptRealtimeApp, "_ensure_asr_client", lambda self: None)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        app._event_loop = asyncio.get_running_loop()
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "modalities": ["audio"],
                    "input_audio_format": "audio/pcmu",
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 500},
                },
            }
        )
        app.pending_user_item_id = "item_1"
        app.pending_transcription_item_id = "item_1"
        app.on_asr_message(SimpleNamespace(result_type="final", text="hello from asr"))
        await asyncio.sleep(0.05)
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert "input_audio_buffer.committed" in event_types
    assert "conversation.item.input_audio_transcription.completed" in event_types
    response = next(event for event in sent if event["type"] == "response.created")
    assert response["response"]["text"] == "hello from asr"


def test_gpt_realtime_asr_resolver_uses_latest_current_turn(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        app.pending_user_item_id = "item_1"
        app.pending_transcription_item_id = "item_1"
        old_turn_id = app._next_turn_id()
        app._asr_text_queue.put((old_turn_id, "old final"))
        latest_turn_id = app._next_turn_id()
        app._asr_text_queue.put((latest_turn_id, "latest final"))
        text = await app._resolve_pending_text()
        return text, ws.sent

    text, sent = asyncio.run(scenario())

    assert text == "latest final"
    transcription = next(event for event in sent if event["type"] == "conversation.item.input_audio_transcription.completed")
    assert transcription["transcript"] == "latest final"


def test_gpt_realtime_asr_final_interrupts_active_response_and_clears_stale_queue(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
    app._server_vad_enabled = True
    app._server_vad_interrupt_response = True
    app._audio_response_active = True
    app._response_cancelled = False
    app.response_queue.put_nowait({"type": "response.output_audio.delta"})
    app._tts_audio_queue = queue.Queue()
    app._tts_audio_queue.put(b"old audio")
    stale_turn_id = app._next_turn_id()
    app._asr_text_queue.put((stale_turn_id, "old final"))

    app.on_asr_message(SimpleNamespace(result_type="final", text="new final from user"))

    queued_turn_id, queued_text = app._asr_text_queue.get_nowait()
    assert app._response_cancelled is True
    assert app._audio_response_active is False
    assert app.response_queue.empty()
    assert app._tts_audio_queue.empty()
    assert queued_turn_id == app._current_turn_id
    assert queued_text == "new final from user"


def test_gpt_realtime_audio_append_does_not_interrupt_active_response_without_asr_final(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    streamed = []
    monkeypatch.setattr(GptRealtimeApp, "_stream_audio_to_asr", lambda self, audio: streamed.append(audio))

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        app._event_loop = asyncio.get_running_loop()
        app._server_vad_enabled = True
        app._server_vad_interrupt_response = True
        app._audio_response_active = True
        app._response_cancelled = False
        app.response_queue.put_nowait({"type": "response.output_audio_transcript.delta", "delta": "queued reply"})
        audio = base64.b64encode(b"\xff" * 160).decode("utf-8")
        await app._handle_input_audio_append({"type": "input_audio_buffer.append", "audio": audio})
        return app, streamed

    app, streamed_audio = asyncio.run(scenario())

    assert streamed_audio == [b"\xff" * 160]
    assert app._response_cancelled is False
    assert app._audio_response_active is True
    assert not app.response_queue.empty()


def test_gpt_realtime_server_vad_pads_silence_and_falls_back_after_audio_input_idle(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    class FakeAsr:
        audio_format = "pcm"
        sample_rate = 16000
        config = {"audio_format": "pcm", "sample_rate": 16000}

        def __init__(self) -> None:
            self.audio = b""
            self.commits = []
            self.enable_server_vad = True

        def start(self):
            pass

        def is_running(self):
            return True

        def recognize_stream(self, audio):
            self.audio += audio

        def commit_audio(self, force=False):
            self.commits.append(force)

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        app._event_loop = asyncio.get_running_loop()
        fake_asr = FakeAsr()
        monkeypatch.setattr(app, "_get_asr_client", lambda args: fake_asr)
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "modalities": ["audio"],
                    "input_audio_format": "audio/pcmu",
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 100},
                },
            }
        )
        audio = base64.b64encode(b"\xff" * 160).decode("utf-8")
        await app._handle_input_audio_append({"type": "input_audio_buffer.append", "audio": audio})
        app._cancel_asr_idle_commit()
        app._last_audio_append_at -= 1.0
        token = app._asr_idle_commit_token
        await app._commit_asr_after_input_idle(token)
        return fake_asr

    fake_asr = asyncio.run(scenario())

    assert len(fake_asr.audio) > 5000
    assert fake_asr.commits == [True]


def test_gpt_realtime_server_vad_partial_asr_is_logged_without_response_queue(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")

    app.on_asr_message(SimpleNamespace(result_type="partial", text="partial words"))

    assert app._asr_text_queue.empty()


def test_gpt_realtime_audio_done_is_sent_when_tts_fails(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    class BrokenTts:
        def is_running(self):
            return False

        def start(self):
            raise RuntimeError("tts unavailable")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        monkeypatch.setattr(app, "_get_tts_client", lambda args: BrokenTts())
        await app._synthesize_audio_response("resp_1", "item_1", "hello")
        return ws.sent

    sent = asyncio.run(scenario())

    assert sent[-1]["type"] == "response.output_audio.done"


def test_gpt_realtime_converts_client_pcmu_audio_for_asr(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    class FakeAsr:
        audio_format = "pcm"
        sample_rate = 16000
        config = {"audio_format": "pcm", "sample_rate": 16000}

        def __init__(self) -> None:
            self.audio = b""
            self.committed = False
            self.enable_server_vad = True

        def start(self):
            pass

        def is_running(self):
            return True

        def recognize_stream(self, audio):
            self.audio = audio

        def commit_audio(self, force=False):
            self.committed = force

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
    fake_asr = FakeAsr()
    monkeypatch.setattr(app, "_get_asr_client", lambda args: fake_asr)
    app.audio_input_format = {"type": "audio/pcmu", "rate": 8000}
    app.input_audio_buffer.extend(b"\xff" * 800)

    app._commit_audio_to_asr()

    assert fake_asr.committed is True
    assert len(fake_asr.audio) > 800
    assert len(fake_asr.audio) % 2 == 0
    assert app.input_audio_buffer == bytearray()


def test_gpt_realtime_converts_tts_audio_for_client_output(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    class FakeTts:
        audio_format = "pcm"
        sample_rate = 16000
        config = {"format": "pcm", "sample_rate": 16000}

        def __init__(self, callback) -> None:
            self.result_callback = callback

        def is_running(self):
            return False

        def start(self):
            pass

        def synthesize(self, messages):
            for message in messages:
                if message == EOS:
                    self.result_callback(EOS)
                else:
                    self.result_callback(b"\x00\x00" * 1600)

        def stop(self):
            pass

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        app.audio_output_format = {"type": "audio/pcmu", "rate": 8000}
        fake_tts = FakeTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._synthesize_audio_response("resp_1", "item_1", "hello")
        return ws.sent

    sent = asyncio.run(scenario())
    delta = next(event for event in sent if event["type"] == "response.output_audio.delta")
    output_audio = base64.b64decode(delta["delta"])

    assert len(output_audio) < 3200
    assert sent[-1]["type"] == "response.output_audio.done"


def test_gpt_realtime_records_tts_source_and_successfully_sent_audio(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setitem(
        g_config,
        "tts",
        {**dict(g_config.get("tts") or {}), "record_audio": True},
    )

    class FakeRecording:
        timeline_path = "timeline.jsonl"

        def __init__(self) -> None:
            self.source = []
            self.client = []
            self.closed_reason = None

        def write_source(self, audio, audio_format, **kwargs):
            self.source.append((audio, audio_format.label()))

        def write_client(self, audio, audio_format):
            self.client.append((audio, audio_format.label()))

        def close(self, reason):
            self.closed_reason = reason
            return {
                "source": "source.wav",
                "client": "client.wav",
                "timeline": self.timeline_path,
                "stages": {},
            }

    class FakeTts:
        audio_format = "pcm"
        sample_rate = 16000
        config = {"format": "pcm", "sample_rate": 16000}
        voice = "Cherry"

        def __init__(self, callback) -> None:
            self.result_callback = callback

        def is_running(self):
            return False

        def start(self):
            pass

        def synthesize(self, messages):
            for message in messages:
                self.result_callback(EOS if message == EOS else b"\x01\x00" * 160)

        def stop(self):
            pass

    recording = FakeRecording()
    monkeypatch.setattr(
        "src.apps.gpt_realtime_app.create_tts_audio_recording",
        lambda **kwargs: recording,
    )

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        fake_tts = FakeTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._synthesize_audio_response("resp_record", "item_1", "hello")

    asyncio.run(scenario())

    assert recording.source
    assert recording.source[0][0] == b"\x01\x00" * 160
    assert recording.client
    assert recording.closed_reason == "completed"


def test_gpt_realtime_records_user_input_audio(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setitem(
        g_config,
        "tts",
        {**dict(g_config.get("tts") or {}), "record_audio": True},
    )

    class FakeUserRecording:
        input_path = "user_active_input.wav"
        timeline_path = "user_active_timeline.jsonl"

        def __init__(self) -> None:
            self.input = []
            self.closed_reason = None

        def write_input(self, audio, audio_format):
            self.input.append((audio, audio_format.label()))

        def close(self, reason):
            self.closed_reason = reason
            return {"input": "user_done_input.wav", "timeline": "user_done_timeline.jsonl", "stages": {}}

    recording = FakeUserRecording()
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_user_audio_recording", lambda **kwargs: recording)

    app = GptRealtimeApp(ws=_FakeWs(), model="travel_agent", user_id="u", session_id="s")
    audio_format = app._client_input_audio_format()
    app._record_asr_stream_audio(b"\x01\x02", b"\x01\x02", audio_format, audio_format)
    app._reset_asr_turn_audio_stats()

    assert recording.input == [(b"\x01\x02", audio_format.label())]
    assert recording.closed_reason == "completed"


def test_gpt_realtime_strips_markdown_before_tts(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    class FakeTts:
        audio_format = "pcm"
        sample_rate = 16000
        config = {"format": "pcm", "sample_rate": 16000}

        def __init__(self, callback) -> None:
            self.result_callback = callback
            self.texts = []

        def is_running(self):
            return False

        def start(self):
            pass

        def synthesize(self, messages):
            for message in messages:
                if message == EOS:
                    self.result_callback(EOS)
                else:
                    self.texts.append(message.text)

        def stop(self):
            pass

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        fake_tts = FakeTts(app.on_tts_message)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: fake_tts)
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await app._synthesize_audio_response(
            "resp_1",
            "item_1",
            "1. **Key Landmarks:** [National Stadium](https://example.com).",
        )
        return fake_tts.texts

    texts = asyncio.run(scenario())

    assert texts == ["Key Landmarks: National Stadium."]


def test_gpt_realtime_ignores_openai_voice_for_qwen_tts(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setitem(g_config, "tts", {"type": "qwen-tts-realtime", "voice": "Cherry"})

    ws = _FakeWs()
    app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")

    app.voice = "alloy"
    assert app._tts_client_overrides() == {"language": "Chinese"}

    app.voice = "Cherry"
    assert app._tts_client_overrides() == {"language": "Chinese", "voice": "Cherry"}


def test_gpt_realtime_uses_shared_app_defaults(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    app = GptRealtimeApp(ws=_FakeWs())

    assert app.user_id == "111111"
    assert app.agent_name == "loop_agent"
    assert app.output_modalities == ["text"]
    assert app.response_queue.maxsize == 128
    assert app.language == "Chinese"
    assert app.voice == "marin"


def test_gpt_realtime_default_session_uses_session_prefix(monkeypatch) -> None:
    _FakeAgentsManager.loaded = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    app = GptRealtimeApp(ws=_FakeWs(), user_id="u")

    assert app.session.startswith("session_")
    assert not app.session.startswith("sess_")
    assert _FakeAgentsManager.loaded[-1][2] == app.session


def test_gpt_realtime_normalizes_legacy_sess_prefix(monkeypatch) -> None:
    _FakeAgentsManager.loaded = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    app = GptRealtimeApp(ws=_FakeWs(), user_id="u", session_id="sess_abc123")

    assert app.session == "session_abc123"
    assert _FakeAgentsManager.loaded[-1][2] == "session_abc123"


def test_gpt_realtime_session_language_updates_agent_and_tts(monkeypatch) -> None:
    _FakeAgentsManager.loaded = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", _FakeAgentsManager)

    async def scenario():
        app = GptRealtimeApp(ws=_FakeWs(), model="travel_agent", user_id="u", session_id="s")
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "language": "English",
                    "output_modalities": ["audio", "text"],
                },
            }
        )
        return app

    app = asyncio.run(scenario())

    assert app.language == "English"
    assert app.agent_args["language"] == "English"
    assert app._tts_client_overrides()["language"] == "English"
    assert app._tts_input_message("Order 123").language == "English"
    assert app.output_modalities == ["audio", "text"]
    assert _FakeAgentsManager.loaded[-1][3]["language"] == "English"


def test_gpt_realtime_response_create_is_serialized(monkeypatch) -> None:
    class AudioAgent:
        name = "travel_agent"

        def generate(self, query, history=None):
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content=f"reply to {query}",
                time="now",
                agent_name=self.name,
            )

    class FakeAgentsManager:
        def __init__(self, user_id=None) -> None:
            self.user_id = user_id

        def load_agent(self, agent_name, user_id, session_id, args):
            return AudioAgent()

    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    active_tts = 0
    max_active_tts = 0

    class FakeTts(_FakeStreamingTts):
        def start(self):
            nonlocal active_tts, max_active_tts
            active_tts += 1
            max_active_tts = max(max_active_tts, active_tts)
            super().start()

        def stop(self):
            nonlocal active_tts
            if self.started:
                active_tts -= 1
            super().stop()

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        queries = iter(["first", "second"])

        async def fake_resolve_pending_text():
            return next(queries)

        monkeypatch.setattr(app, "_resolve_pending_text", fake_resolve_pending_text)
        monkeypatch.setattr(app, "_get_tts_client", lambda args: FakeTts(app.on_tts_message))
        monkeypatch.setattr(app, "_release_tts_client", lambda client: None)
        await asyncio.gather(
            app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["audio"]}}),
            app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["audio"]}}),
        )
        return ws.sent

    sent = asyncio.run(scenario())

    assert max_active_tts == 1
    assert [event["type"] for event in sent].count("response.output_audio.done") == 2


def test_gpt_realtime_passes_client_tools_and_function_call_output(monkeypatch, development_tools) -> None:
    agent = _FakeRealtimeToolAgent()
    persisted_tool_results = []

    class FakeAgentsManager:
        def __init__(self, user_id=None) -> None:
            self.user_id = user_id

        def load_agent(self, agent_name, user_id, session_id, args):
            return agent

    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: None)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_tool_result", lambda **kwargs: persisted_tool_results.append(kwargs))
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="live_model", user_id="u", session_id="s")
        await app._handle_session_update(
            {
                "type": "session.update",
                "session": {
                    "output_modalities": ["text"],
                    "tools": [
                        {
                            "type": "function",
                            "name": "get_order_status",
                            "description": "Get order status.",
                            "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}},
                        }
                    ],
                    "tool_choice": "auto",
                },
            }
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["text"]}})
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "function_call_output",
                    "call_id": "call_1",
                    "output": "{\"status\":\"shipped\"}",
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["text"]}})
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert agent.tools[0]["name"] == "get_order_status"
    assert "response.function_call_arguments.done" in event_types
    tool_event = next(event for event in sent if event["type"] == "response.function_call_arguments.done")
    assert tool_event["call_id"] == "call_1"
    assert tool_event["name"] == "get_order_status"
    assert tool_event["arguments"] == "{\"order_id\":\"A-1001\"}"
    assert "conversation.item.created" in event_types
    done_events = [event for event in sent if event["type"] == "response.done"]
    assert done_events[-1]["response"]["output"][0]["content"][0]["text"] == "status: {\"status\":\"shipped\"}"
    assert persisted_tool_results == [
        {
            "user_id": "u",
            "session_id": "s",
            "tool_call_id": "call_1",
            "tool_name": "get_order_status",
            "content": "{\"status\":\"shipped\"}",
            "agent_name": "live_model",
            "source": "gpt_realtime_app",
            "success": True,
        }
    ]


def test_gpt_realtime_does_not_persist_realtime_tool_preface_twice(monkeypatch, development_tools) -> None:
    class PrefaceToolAgent:
        name = "live_model"

        def set_realtime_tools(self, tools, tool_choice="auto"):
            pass

        def has_pending_realtime_tool_output(self):
            return False

        def generate(self, query, history=None):
            yield ChunkMessage(
                chunk_type="final_chunk",
                data_type="text",
                content="Let me check what options are available. ",
                time="now",
                agent_name=self.name,
            )
            yield ChunkMessage(
                chunk_type="intermediate_chunk",
                data_type="realtime_function_call",
                content={
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": "get_product_details", "arguments": "{\"product_id\":\"P-1\"}"},
                },
                time="now",
                agent_name=self.name,
            )

    class FakeAgentsManager:
        def __init__(self, user_id=None) -> None:
            self.user_id = user_id

        def load_agent(self, agent_name, user_id, session_id, args):
            return PrefaceToolAgent()

    persisted_messages = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.AgentsManager", FakeAgentsManager)
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_message", lambda **kwargs: persisted_messages.append(kwargs))
    monkeypatch.setattr("src.apps.gpt_realtime_app.create_message_id", lambda: "msg_1")

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="live_model", user_id="u", session_id="s")
        await app._handle_session_update(
            {"type": "session.update", "session": {"output_modalities": ["text"], "model": "live_model"}}
        )
        await app._handle_conversation_item_create(
            {
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "hello"}],
                },
            }
        )
        await app._handle_response_create({"type": "response.create", "response": {"output_modalities": ["text"]}})
        return ws.sent

    sent = asyncio.run(scenario())
    event_types = [event["type"] for event in sent]

    assert "response.function_call_arguments.done" in event_types
    assert not [
        message
        for message in persisted_messages
        if message.get("role") == "assistant" and message.get("record_type") == "final_result"
    ]
    done = next(event for event in sent if event["type"] == "response.done")
    assert done["response"]["output"][0]["content"][0]["text"] == "Let me check what options are available. "


def test_gpt_realtime_persists_client_events_with_sanitized_audio(monkeypatch) -> None:
    captured_events = []
    captured_prompts = []
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_session_event", lambda **kwargs: captured_events.append(kwargs))
    monkeypatch.setattr("src.apps.gpt_realtime_app.append_system_prompt_history", lambda **kwargs: captured_prompts.append(kwargs))

    async def scenario():
        ws = _FakeWs()
        app = GptRealtimeApp(ws=ws, model="travel_agent", user_id="u", session_id="s")
        await app._handle_client_text(
            json.dumps(
                {
                    "type": "session.update",
                    "event_id": "evt_session",
                    "session": {
                        "instructions": "client instructions",
                        "tools": [
                            {
                                "type": "function",
                                "name": "get_order_details",
                                "parameters": {"type": "object", "properties": {"order_id": {"type": "string"}}},
                            }
                        ],
                    },
                }
            )
        )
        await app._handle_client_text(json.dumps({"type": "input_audio_buffer.append", "event_id": "evt_audio_1", "audio": "a" * 300}))
        await app._handle_client_text(json.dumps({"type": "input_audio_buffer.commit", "event_id": "evt_commit"}))

    asyncio.run(scenario())

    assert captured_events[0]["event_type"] == "realtime_client_event"
    assert captured_events[0]["data_type"] == "realtime_client_event"
    assert captured_events[0]["extra"]["eventType"] == "session.update"
    assert captured_events[0]["extra"]["payload"]["session"]["instructions"] == "client instructions"
    assert captured_events[0]["extra"]["payload"]["session"]["tools"][0]["name"] == "get_order_details"
    assert captured_prompts[0]["user_id"] == "u"
    assert captured_prompts[0]["session_id"] == "s"
    assert captured_prompts[0]["prompt"] == "client instructions"
    assert captured_prompts[0]["agent_name"] == "travel_agent"
    assert captured_prompts[0]["model_name"] == "travel_agent"
    assert captured_prompts[0]["source"] == "Realtime Client session.update"
    audio_batch = next(event for event in captured_events if event["extra"]["eventType"] == "input_audio_buffer.append.batch")
    audio_payload = audio_batch["extra"]["payload"]
    assert audio_payload["count"] == 1
    assert audio_payload["events"][0]["audio"]["omitted"] is True
    assert audio_payload["events"][0]["audio"]["length"] == 300


def test_live_model_delegates_to_backend_and_emits_client_tool_call(monkeypatch) -> None:
    class FrontProvider:
        def __init__(self) -> None:
            self.kwargs = {}

        def chat_completion(self, **kwargs):
            self.kwargs = kwargs
            return [
                ProviderResponse(
                    choices=[
                        ProviderChoice(
                            delta=type(
                                "Delta",
                                (),
                                {
                                    "content": None,
                                    "tool_calls": [
                                        ProviderToolCall(
                                            index=0,
                                            id="call_1",
                                            function=ProviderFunction(
                                                name="llm_agent",
                                                arguments="{\"query\":\"where is my order?\"}",
                                            ),
                                        )
                                    ],
                                    "get": lambda self, key, default=None: getattr(self, key, default),
                                },
                            )(),
                            finish_reason="tool_calls",
                        )
                    ]
                ),
            ]

    class BackendProvider:
        def __init__(self) -> None:
            self.kwargs = {}

        def chat_completion(self, **kwargs):
            self.kwargs = kwargs
            return [
                ProviderResponse(
                    choices=[
                        ProviderChoice(
                            delta=type(
                                "Delta",
                                (),
                                {
                                    "content": None,
                                    "tool_calls": [
                                        ProviderToolCall(
                                            index=0,
                                            id="client_call_1",
                                            function=ProviderFunction(
                                                name="get_order_status",
                                                arguments="{\"order",
                                            ),
                                        )
                                    ],
                                    "get": lambda self, key, default=None: getattr(self, key, default),
                                },
                            )()
                        )
                    ]
                ),
                ProviderResponse(
                    choices=[
                        ProviderChoice(
                            delta=type(
                                "Delta",
                                (),
                                {
                                    "content": None,
                                    "tool_calls": [
                                        ProviderToolCall(
                                            index=0,
                                            function=ProviderFunction(arguments="_id\":\"A-1001\"}"),
                                        )
                                    ],
                                    "get": lambda self, key, default=None: getattr(self, key, default),
                                },
                            )(),
                            finish_reason="tool_calls",
                        )
                    ]
                ),
            ]

    front_provider = FrontProvider()
    backend_provider = BackendProvider()
    agent = object.__new__(LiveModel)
    agent.name = "live_model"
    agent.user_id = "u"
    agent.session_id = "s"
    agent.args = {}
    agent.temperature = None
    agent.use_emotion = False
    agent.language = None
    agent.memory = None
    agent.max_conversation_docs = 10
    agent.llm_provider = front_provider
    agent.backend_llm_provider = backend_provider
    agent.backend_model_name = "big-model"
    agent.realtime_tools = []
    agent.realtime_tool_choice = "auto"
    agent._front_messages = []
    agent._backend_messages = []
    agent._pending_tool_calls = {}
    agent._pending_tool_outputs = []
    agent.tool_calls = []
    monkeypatch.setattr(agent, "_persist_session_system_prompt", lambda prompt: None)
    monkeypatch.setattr(agent, "_persist_session_tool_calls", lambda content, tool_calls, **kwargs: None)
    monkeypatch.setattr(agent, "_get_context", lambda query, use_emotion=False, language=None: "system")
    monkeypatch.setattr(agent, "_backend_context", lambda query, use_emotion=False, language=None: "backend system")

    agent.set_realtime_tools(
        [
            {
                "type": "function",
                "name": "get_order_status",
                "description": "Get order status.",
                "parameters": {"type": "object"},
            }
        ]
    )
    chunks = list(agent.generate("where is my order?", history=[]))

    assert front_provider.kwargs["tools"][0]["function"]["name"] == "llm_agent"
    assert backend_provider.kwargs["tools"][0]["function"]["name"] == "get_order_status"
    assert chunks[0].data_type == "realtime_function_call"
    assert chunks[0].content["id"] == "client_call_1"
    assert chunks[0].content["function"]["arguments"] == "{\"order_id\":\"A-1001\"}"
    assert agent.add_function_call_output("client_call_1", "{\"status\":\"shipped\"}") is True
    assert agent.has_pending_realtime_tool_output() is True
