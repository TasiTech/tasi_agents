from src.agent.providers.llm.deepseek_provider import DeepSeekProvider


class _FakeResponse:
    status_code = 200
    text = '{"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}]}'
    content = text.encode("utf-8")

    def json(self):
        return {
            "choices": [
                {
                    "message": {"content": "ok"},
                    "finish_reason": "stop",
                }
            ]
        }

    def raise_for_status(self):
        return None


def _make_provider() -> DeepSeekProvider:
    return DeepSeekProvider(
        model_name="deepseek-chat",
        config={
            "base_url": "https://api.deepseek.com/v1",
            "api_key": "test-key",
        },
    )


def test_deepseek_provider_omits_tool_choice_from_payload(monkeypatch) -> None:
    captured = {}
    provider = _make_provider()

    def fake_post(*args, **kwargs):
        captured.update(kwargs)
        return _FakeResponse()

    monkeypatch.setattr("src.agent.providers.llm.openai_provider.requests.post", fake_post)

    provider.chat_completion(
        messages=[{"role": "user", "content": "hello"}],
        stream=False,
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "search",
                    "description": "Search",
                    "parameters": {"type": "object", "properties": {}},
                },
            }
        ],
        tool_choice="auto",
    )

    assert "tools" in captured["json"]
    assert "tool_choice" not in captured["json"]


def test_deepseek_provider_normalizes_missing_tool_schema_type() -> None:
    provider = _make_provider()

    tools = [
        {
            "type": "function",
            "function": {
                "name": "agent-mbti",
                "description": "skill tool",
                "parameters": {},
            },
        }
    ]

    normalized = provider._normalize_tools_for_deepseek(tools)

    assert normalized is not None
    assert normalized[0]["function"]["parameters"] == {"type": "object", "properties": {}}


def test_deepseek_provider_normalizes_null_tool_schema() -> None:
    provider = _make_provider()

    tools = [
        {
            "type": "function",
            "function": {
                "name": "agent-mbti",
                "description": "skill tool",
                "parameters": None,
            },
        }
    ]

    normalized = provider._normalize_tools_for_deepseek(tools)

    assert normalized is not None
    assert normalized[0]["function"]["parameters"] == {"type": "object", "properties": {}}


def test_deepseek_provider_drops_malformed_historical_tool_trace() -> None:
    provider = _make_provider()

    normalized = provider._normalize_messages_for_deepseek(
        [
            {"role": "system", "content": "You are helpful."},
            {"role": "user", "content": "question 1"},
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "legacy_call_1",
                        "type": "function",
                        "function": {
                            "name": "browser_open",
                            "arguments": '{"url":"https://example.com"}',
                        },
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "legacy_call_1", "content": "opened"},
            {"role": "assistant", "content": "old final answer"},
            {"role": "user", "content": "question 2"},
        ]
    )

    assert not any(message.get("tool_calls") for message in normalized)
    assert not any(message.get("tool_call_id") == "legacy_call_1" for message in normalized)
    assert normalized[-1] == {"role": "user", "content": "question 2"}


def test_deepseek_provider_keeps_historical_tool_trace_with_reasoning() -> None:
    provider = _make_provider()

    normalized = provider._normalize_messages_for_deepseek(
        [
            {
                "role": "assistant",
                "content": "",
                "reasoning_content": "reasoning",
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "browser_open", "arguments": "{}"},
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "call_1", "content": "opened"},
        ]
    )

    assert normalized[0]["tool_calls"][0]["id"] == "call_1"
    assert normalized[1]["tool_call_id"] == "call_1"


def test_deepseek_provider_preserves_loaded_skill_text_without_reasoning() -> None:
    provider = _make_provider()
    messages = [
        {"role": "user", "content": "Prepare a report"},
        {"role": "assistant", "content": "I will read the relevant skill.", "tool_calls": [
            {"id": "skill-read", "type": "function", "function": {
                "name": "load_skill", "arguments": '{"name":"report-writer"}',
            }},
        ]},
        {"role": "tool", "tool_call_id": "skill-read", "content": "Use the report template."},
    ]
    normalized = provider._normalize_messages_for_deepseek(messages)
    assert len(normalized) == 3
    assert normalized[1]["content"] == "I will read the relevant skill."
    assert "tool_calls" not in normalized[1]
    assert normalized[2] == {"role": "user", "content": "## Loaded skill guidance\nUse the report template."}
    assert messages[1]["tool_calls"]
