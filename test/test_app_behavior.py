from types import SimpleNamespace

from src.apps.base_app import BaseApp


def test_base_app_initializes_shared_defaults() -> None:
    app = BaseApp()

    assert app.user_id == "111111"
    assert app.session == "default_session"
    assert app.agent_name == "loop_agent"
    assert app.output_modalities == ["text"]
    assert app.language == "Chinese"
    assert app.response_queue.maxsize == 128


def test_app_behavior_routes_language_to_tts_message_and_client() -> None:
    app = BaseApp()

    assert app._set_response_language("English") is True
    assert app._tts_client_overrides() == {"language": "English"}
    assert app._tts_input_message("Order 123").language == "English"


def test_app_behavior_shares_interrupt_and_modality_rules() -> None:
    app = BaseApp()

    assert app.should_interrupt(SimpleNamespace(text="Yes, please continue.")) is False
    assert app.should_interrupt(SimpleNamespace(text="Please stop talking.")) is True
    assert app._normalize_output_modalities(["audio", "text", "audio"]) == ["audio", "text"]
    assert app._normalize_output_modalities(None) == ["text"]
