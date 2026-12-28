import json
import logging

import requests
import pytest

from src.agent.providers.llm.openai_provider import OpenAIProvider
from src.agent.providers.llm.vllm_provider import VLLMProvider


class _FakeResponse:
    def __init__(self, status_code: int = 200, payload: dict | None = None, text: str = "") -> None:
        self.status_code = status_code
        self._payload = payload or {
            "choices": [
                {
                    "message": {"content": "ok"},
                    "finish_reason": "stop",
                }
            ]
        }
        self.text = text or str(self._payload)
        self.content = self.text.encode("utf-8")

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"status={self.status_code}", response=self)


def _make_provider() -> OpenAIProvider:
    return OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
            "max_retries": 2,
            "retry_delay": 0,
            "retry_backoff": 1,
        },
    )


def test_openai_provider_defaults_request_timeout_to_sixty_seconds(monkeypatch):
    captured = {}
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
    )

    assert captured["timeout"] == 60.0


def test_openai_provider_applies_configured_generation_parameters(monkeypatch):
    sent = []

    def fake_post(*args, **kwargs):
        sent.append(kwargs["json"])
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)
    provider = _make_provider()
    provider.config["extra_body"] = {"temperature": 0.7, "seed": 12}
    provider.config["generation"] = {
        "temperature": 0,
        "top_p": 0.8,
        "frequency_penalty": None,
        "max_completion_tokens": 512,
        "messages": ["not a generation parameter"],
    }
    messages = [{"role": "user", "content": "hello"}]
    provider.chat_completion(messages=messages, stream=True)
    assert sent[-1]["temperature"] == 0
    assert sent[-1]["top_p"] == 0.8
    assert sent[-1]["max_completion_tokens"] == 512
    assert sent[-1]["seed"] == 12
    assert sent[-1]["messages"] == messages
    assert "frequency_penalty" not in sent[-1]

    provider.chat_completion(messages=messages, stream=False, temperature=0.25)
    assert sent[-1]["temperature"] == 0.25

    provider.config["generation"] = {}
    provider.chat_completion(messages=messages, stream=False)
    assert sent[-1]["temperature"] == 0.7
    assert "top_p" not in sent[-1]
    assert "max_completion_tokens" not in sent[-1]


def test_openai_provider_defaults_stream_request_timeout_to_five_minutes(monkeypatch):
    captured = {}
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    response = provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=True,
    )

    assert captured["timeout"] == 300.0
    assert iter(response) is response


def test_stream_usage_is_requested_only_for_supported_or_configured_endpoints(monkeypatch):
    sent = []

    def fake_post(*args, **kwargs):
        sent.append(kwargs["json"])
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)
    official = OpenAIProvider(model_name="mock", config={"base_url": "https://api.openai.com/v1"})
    official.chat_completion(messages=[], stream=True)
    assert sent[-1]["stream_options"] == {"include_usage": True}
    compatible = _make_provider()
    compatible.chat_completion(messages=[], stream=True)
    assert "stream_options" not in sent[-1]
    compatible.config["extra_body"] = {"stream_options": {"include_usage": True}}
    compatible.chat_completion(messages=[], stream=True)
    assert sent[-1]["stream_options"] == {"include_usage": True}
    compatible.chat_completion(messages=[], stream=False)
    assert "stream_options" not in sent[-1]


def test_openai_provider_uses_configured_stream_timeout(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
            "timeout": 60,
            "stream_timeout": 180,
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=True,
    )

    assert captured["timeout"] == 180.0


def test_openai_provider_explicit_low_timeout_does_not_shorten_stream_timeout(monkeypatch):
    captured = {}
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=True,
        timeout=60,
    )

    assert captured["timeout"] == 300.0


def test_openai_provider_uses_configured_timeout(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
            "timeout": 90,
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
    )

    assert captured["timeout"] == 90.0


def test_openai_provider_retries_on_timeout(monkeypatch):
    provider = _make_provider()
    calls = {"count": 0}

    def fake_post(*args, **kwargs):
        calls["count"] += 1
        if calls["count"] == 1:
            raise requests.Timeout("request timed out")
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    response = provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
    )

    assert calls["count"] == 2
    assert response.choices[0].message.content == "ok"


def test_optional_nonstream_model_request_is_bounded_and_does_not_retry(monkeypatch):
    provider = _make_provider()
    attempts = []

    def unavailable(*args, **kwargs):
        attempts.append(kwargs)
        raise requests.Timeout("no model response")

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", unavailable)
    with pytest.raises(RuntimeError, match="1 attempts"):
        provider.chat_completion(messages=[], stream=False, auxiliary=True, timeout=120,
                                 response_format={"type": "json_object"})

    assert [call["timeout"] for call in attempts] == [6.0]
    assert "auxiliary" not in attempts[0]["json"]


def test_openai_provider_retries_on_retryable_status(monkeypatch):
    provider = _make_provider()
    calls = {"count": 0}

    def fake_post(*args, **kwargs):
        calls["count"] += 1
        if calls["count"] == 1:
            return _FakeResponse(status_code=503, text="server busy")
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    response = provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
    )

    assert calls["count"] == 2
    assert response.choices[0].message.content == "ok"


def test_openai_provider_does_not_retry_on_non_retryable_status(monkeypatch):
    provider = _make_provider()
    calls = {"count": 0}

    def fake_post(*args, **kwargs):
        calls["count"] += 1
        return _FakeResponse(status_code=400, text="bad request")

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    try:
        provider.chat_completion(
            messages=[{"role": "user", "content": "hello"}],
            stream=False,
        )
        assert False, "Expected RuntimeError for non-retryable status"
    except RuntimeError as exc:
        assert "status 400" in str(exc)

    assert calls["count"] == 1


def test_openai_provider_formats_utf8_error_message(monkeypatch):
    provider = _make_provider()
    provider.max_retries = 0
    error_payload = {
        "error": {
            "message": "当前分组上游负载已饱和，请稍后重试",
            "type": "new_api_error",
        },
        "request_id": "req-123",
    }

    def fake_post(*args, **kwargs):
        return _FakeResponse(
            status_code=429,
            text=json.dumps(error_payload, ensure_ascii=False),
        )

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    try:
        provider.chat_completion(
            messages=[{"role": "user", "content": "hello"}],
            stream=False,
        )
        assert False, "Expected RuntimeError for 429"
    except RuntimeError as exc:
        message = str(exc)
        assert "status 429" in message
        assert "当前分组上游负载已饱和，请稍后重试" in message
        assert "request_id=req-123" in message


def test_openai_provider_skips_response_format_when_disabled(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
            "supports_response_format": False,
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        response_format={"type": "json_object"},
    )

    assert "response_format" not in captured["json"]


def test_openai_provider_uses_model_name_as_request_model(monkeypatch):
    captured = {}
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
    )

    assert captured["json"]["model"] == "test-model"


def test_openai_provider_logs_model_params_without_message_text(monkeypatch, caplog):
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    with caplog.at_level(logging.INFO):
        provider.chat_completion(
            messages=[{"role": "user", "content": "private message text"}],
            stream=False,
            temperature=0.3,
            top_p=0.8,
        )

    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert "Starting LLM request" in logs
    assert "test-model" in logs
    assert '"temperature":0.3' in logs
    assert '"top_p":0.8' in logs
    assert '"message_count":1' in logs
    assert "private message text" not in logs


def test_openai_provider_omits_max_tokens_from_payload(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
            "max_tokens": 4096,
            "extra_body": {"max_tokens": 2048, "temperature": 0.1},
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        max_tokens=1024,
    )

    assert "max_tokens" not in captured["json"]
    assert captured["json"]["temperature"] == 0.1


def test_openai_provider_normalizes_legacy_completions_url():
    provider = OpenAIProvider(
        model_name="test-model",
        config={
            "base_url": "http://localhost:8000/v1/completions",
            "api_key": "test-key",
        },
    )

    assert provider._build_url() == "http://localhost:8000/v1/chat/completions"


def test_openai_provider_maps_reasoning_mode_to_qwen_enable_thinking(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="qwen3.6-plus",
        config={
            "vendor": "qwen",
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "api_key": "test-key",
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        reasoning_enabled=False,
    )

    assert captured["json"]["enable_thinking"] is False


def test_openai_provider_skips_reasoning_mode_without_mapping(monkeypatch):
    captured = {}
    provider = OpenAIProvider(
        model_name="plain-model",
        config={
            "base_url": "https://example.com/v1",
            "api_key": "test-key",
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        reasoning_enabled=False,
    )

    assert "enable_thinking" not in captured["json"]


def test_vllm_provider_maps_reasoning_mode_to_chat_template_kwargs(monkeypatch):
    captured = {}
    provider = VLLMProvider(
        model_name="plain-vllm-model",
        config={
            "vendor": "vllm",
            "base_url": "http://localhost:8000/v1",
            "api_key": "test-key",
            "extra_body": {"chat_template_kwargs": {"foo": "bar"}},
        },
    )

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        reasoning_enabled=False,
    )

    assert captured["json"]["chat_template_kwargs"] == {
        "foo": "bar",
        "enable_thinking": False,
    }


def test_openai_provider_retries_without_response_format_after_timeout(monkeypatch):
    provider = _make_provider()
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(kwargs["json"].copy())
        if len(calls) == 1:
            raise requests.Timeout("request timed out")
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    response = provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        response_format={"type": "json_object"},
    )

    assert len(calls) == 2
    assert calls[0]["response_format"] == {"type": "json_object"}
    assert "response_format" not in calls[1]
    assert response.choices[0].message.content == "ok"
