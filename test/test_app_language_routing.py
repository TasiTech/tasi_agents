from src.apps.bi_streaming_app import BiStreamingApp
from src.apps.interactive_app import InteractiveApp
from src.common.constants import ResponseMessageType
from src.common.messages import AppRequestMessage, Message


class _FakeAudioClient:
    def __init__(self, config=None) -> None:
        self.config = dict(config or {})
        self.language = self.config.get("language")
        self.started = False
        self.stopped = False
        self.closed = False

    def start(self) -> None:
        self.started = True

    def stop(self) -> None:
        self.stopped = True

    def close(self) -> None:
        self.closed = True

    def is_running(self) -> bool:
        return self.started and not self.stopped


class _FakeAgent:
    name = "fake"


class _FakeAgentsManager:
    def __init__(self, *args, **kwargs) -> None:
        pass

    def load_agent(self, *args, **kwargs):
        return _FakeAgent()


def test_interactive_app_uses_auto_asr_language_when_response_language_is_english(monkeypatch) -> None:
    captured = {}

    def fake_get_asr_client(self, overrides=None):
        captured.update(overrides or {})
        return _FakeAudioClient(overrides)

    monkeypatch.setattr("src.apps.interactive_app.AgentsManager", _FakeAgentsManager)
    monkeypatch.setattr(InteractiveApp, "_get_asr_client", fake_get_asr_client)

    req = AppRequestMessage(
        user_id="u",
        session_id="s",
        response_type=ResponseMessageType.MESSAGE_TYPE_MIXED.value,
        agent_name="fake",
        agent_args={"language": "English"},
        message=Message(audio="AA=="),
        history=[],
    )

    app = InteractiveApp(req)

    assert app.language == "English"
    assert captured["language"] == "auto"
    assert app.asr.started is True


def test_interactive_app_defaults_response_language_when_unspecified(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.interactive_app.AgentsManager", _FakeAgentsManager)

    req = AppRequestMessage(
        user_id="u",
        session_id="s",
        response_type=ResponseMessageType.MESSAGE_TYPE_TEXT.value,
        agent_name="fake",
        agent_args={},
        message=Message(text="hello"),
        history=[],
    )

    app = InteractiveApp(req)

    assert app.language == "Chinese"
    assert app.asr is None


def test_interactive_app_resolves_missing_request_identity_from_app_defaults(monkeypatch) -> None:
    monkeypatch.setattr("src.apps.interactive_app.AgentsManager", _FakeAgentsManager)

    app = InteractiveApp(AppRequestMessage())

    assert app.user_id == "111111"
    assert app.session == "default_session"
    assert app.agent_name == "loop_agent"
    assert app.response_type == "text"


def test_bi_streaming_app_initializes_asr_with_auto_language(monkeypatch) -> None:
    captured = {}

    def fake_get_asr_client(self, overrides=None):
        captured.update(overrides or {})
        return _FakeAudioClient(overrides)

    monkeypatch.setattr(BiStreamingApp, "_get_asr_client", fake_get_asr_client)
    monkeypatch.setattr(BiStreamingApp, "_get_tts_client", lambda self, overrides=None: _FakeAudioClient(overrides))

    app = BiStreamingApp(ws=object())
    try:
        assert app.language == "Chinese"
        assert captured["language"] == "auto"
        assert app.asr.started is True
    finally:
        app.close()


def test_streaming_apps_share_default_identity_and_queue_capacity(monkeypatch) -> None:
    monkeypatch.setattr(BiStreamingApp, "_get_asr_client", lambda self, overrides=None: _FakeAudioClient(overrides))
    monkeypatch.setattr(BiStreamingApp, "_get_tts_client", lambda self, overrides=None: _FakeAudioClient(overrides))

    app = BiStreamingApp(ws=object())
    try:
        assert app.user_id == "111111"
        assert app.session == "default_session"
        assert app.agent_name == "loop_agent"
        assert app.output_modalities == ["text"]
        assert app.response_queue.maxsize == 128
        assert app.tts.language == "Chinese"
    finally:
        app.close()
