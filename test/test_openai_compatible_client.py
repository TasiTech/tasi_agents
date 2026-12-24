import requests
import logging
import pytest

from src.knowledge_base.embeddings.openai_compatible_client import OpenAICompatibleClient


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict | None = None, text: str = "") -> None:
        self.status_code = status_code
        self._payload = payload or {"data": [{"index": 0, "embedding": [0.1, 0.2]}]}
        self.text = text

    def json(self):
        return self._payload


def test_request_body_omits_zero_dimensions():
    client = OpenAICompatibleClient(
        {
            "base_url": "http://localhost:8000/v1",
            "dimensions": 0,
        },
        default_endpoint_path="embeddings",
    )

    body = client.request_body("embedding-model", {"input": ["hello"]})

    assert body == {"model": "embedding-model", "input": ["hello"]}


def test_request_body_omits_provider_metadata():
    client = OpenAICompatibleClient(
        {
            "endpoint": "http://localhost:8000/v1/embeddings",
            "provider": "vllm",
            "vendor": "vllm",
        },
        default_endpoint_path="embeddings",
    )

    body = client.request_body("embedding-model", {"input": ["hello"]})

    assert body == {"model": "embedding-model", "input": ["hello"]}


def test_resolve_endpoint_keeps_vllm_v2_embed_base_url():
    client = OpenAICompatibleClient(
        {
            "base_url": "http://localhost:8000/v2/embed",
        },
        default_endpoint_path="embeddings",
    )

    assert client.endpoint == "http://localhost:8000/v2/embed"


def test_resolve_endpoint_keeps_chat_completions_base_url():
    client = OpenAICompatibleClient(
        {
            "base_url": "http://localhost:8000/v1/chat/completions",
        },
        default_endpoint_path="chat/completions",
    )

    assert client.endpoint == "http://localhost:8000/v1/chat/completions"


def test_request_retries_without_unsupported_dimensions(monkeypatch):
    calls = []
    client = OpenAICompatibleClient(
        {
            "base_url": "http://localhost:8000/v1",
            "dimensions": 1024,
            "retry_delay": 0,
        },
        default_endpoint_path="embeddings",
    )

    def fake_post(*args, **kwargs):
        calls.append(kwargs["json"].copy())
        if len(calls) == 1:
            return _FakeResponse(
                400,
                text='{"error":{"message":"Model does not support matryoshka representation, changing output dimensions will lead to poor results."}}',
            )
        return _FakeResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)

    response = client.request(client.request_body("embedding-model", {"input": ["hello"]}))

    assert response["data"][0]["embedding"] == [0.1, 0.2]
    assert calls == [
        {"model": "embedding-model", "input": ["hello"], "dimensions": 1024},
        {"model": "embedding-model", "input": ["hello"]},
    ]


def test_request_reports_context_limit_without_retrying(monkeypatch):
    calls = []
    client = OpenAICompatibleClient(
        {"base_url": "http://localhost:8000/v1", "retry_delay": 0},
        default_endpoint_path="embeddings",
    )
    error = (
        '{"error":{"message":"The decoder prompt (length 1278) is longer than '
        'the maximum model length of 1024. Make sure that `max_model_len` is no '
        'smaller than the number of text tokens plus multimodal tokens as well."}}'
    )

    def fake_post(*args, **kwargs):
        calls.append(kwargs["json"].copy())
        return _FakeResponse(400, text=error)

    def unexpected_sleep(_):
        pytest.fail("A context limit error must not trigger retry backoff")

    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr("src.knowledge_base.embeddings.openai_compatible_client.time.sleep", unexpected_sleep)

    with pytest.raises(ValueError) as exc_info:
        client.request(client.request_body("embedding-model", {"input": ["long text"]}))

    assert len(calls) == 1
    message = str(exc_info.value)
    assert "after 1 attempts" in message
    assert "endpoint=http://localhost:8000/v1/embeddings" in message
    assert "model=embedding-model" in message
    assert error in message
    assert "--max-model-len" in message
    assert "shorten/split" in message
    assert "image resolution" in message


@pytest.mark.parametrize("status_code", [400, 401, 403, 404, 422])
def test_request_does_not_retry_permanent_client_errors(monkeypatch, status_code):
    calls = []
    client = OpenAICompatibleClient(
        {"base_url": "http://localhost:8000/v1", "retry_delay": 0},
        default_endpoint_path="rerank",
    )

    def fake_post(*args, **kwargs):
        calls.append(kwargs["json"].copy())
        return _FakeResponse(status_code, text="Request rejected")

    monkeypatch.setattr(requests, "post", fake_post)

    with pytest.raises(ValueError, match=f"status={status_code}"):
        client.request({"model": "rerank-model", "query": "query", "documents": ["doc"]})

    assert len(calls) == 1


@pytest.mark.parametrize("failure", [408, 409, 425, 429, 500, 503, requests.Timeout("timed out")])
def test_request_still_retries_transient_failures(monkeypatch, failure):
    calls = []
    delays = []
    client = OpenAICompatibleClient(
        {"base_url": "http://localhost:8000/v1", "retry_delay": 0.25},
        default_endpoint_path="embeddings",
    )

    def fake_post(*args, **kwargs):
        calls.append(kwargs["json"].copy())
        if len(calls) == 1:
            if isinstance(failure, Exception):
                raise failure
            return _FakeResponse(failure, text="Temporary failure")
        return _FakeResponse(200)

    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr("src.knowledge_base.embeddings.openai_compatible_client.time.sleep", delays.append)

    response = client.request({"model": "embedding-model", "input": ["hello"]})

    assert response["data"][0]["embedding"] == [0.1, 0.2]
    assert len(calls) == 2
    assert calls[0] == calls[1]
    assert delays == [0.25]


def test_request_with_zero_max_retries_makes_one_attempt(monkeypatch):
    client = OpenAICompatibleClient(
        {"base_url": "http://localhost:8000/v1", "max_retries": 0},
        default_endpoint_path="embeddings",
    )
    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: _FakeResponse(503, text="Unavailable"))

    with pytest.raises(ValueError, match="after 1 attempts"):
        client.request({"model": "embedding-model", "input": ["hello"]})


def test_request_logs_model_params_without_payload_text(monkeypatch, caplog):
    client = OpenAICompatibleClient(
        {
            "endpoint": "http://localhost:8000/v1/chat/completions",
            "retry_delay": 0,
        },
        default_endpoint_path="chat/completions",
    )

    def fake_post(*args, **kwargs):
        return _FakeResponse(200, payload={"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr(requests, "post", fake_post)

    with caplog.at_level(logging.INFO):
        client.request(
            client.request_body(
                "caption-model",
                {
                    "messages": [{"role": "user", "content": "secret prompt text"}],
                    "temperature": 0.2,
                    "max_tokens": 256,
                    "enable_thinking": False,
                },
            )
        )

    logs = "\n".join(record.getMessage() for record in caplog.records)
    assert "Starting OpenAI-compatible request" in logs
    assert "caption-model" in logs
    assert '"temperature":0.2' in logs
    assert '"max_tokens":256' in logs
    assert '"enable_thinking":false' in logs
    assert '"message_count":1' in logs
    assert "secret prompt text" not in logs
