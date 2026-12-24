from pathlib import Path

from src.common.session_store import (
    append_session_event,
    append_session_tool_calls,
    append_session_tool_result,
    append_session_message,
    append_system_prompt_history,
    history_records_from_session,
    list_session_ids,
    read_session_record,
    update_session_metadata,
    update_session_usage,
)


def test_session_store_upserts_streamed_assistant_message(tmp_path: Path) -> None:
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="user",
        content="hello",
        source="test",
        record_type="user_text",
        sessions_dir=tmp_path,
    )
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="partial",
        message_id="assistant_1",
        source="test",
        record_type="final_result",
        sessions_dir=tmp_path,
    )
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="partial answer",
        message_id="assistant_1",
        source="test",
        record_type="final_result",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)

    assert record is not None
    assert [message["role"] for message in record["messages"]] == ["user", "assistant"]
    assert record["messages"][1]["content"] == "partial answer"


def test_session_store_normalizes_legacy_sess_prefix_to_session_prefix(tmp_path: Path) -> None:
    append_session_message(
        user_id="u1",
        session_id="sess_abc123",
        role="user",
        content="hello",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="sess_abc123", sessions_dir=tmp_path)

    assert (tmp_path / "session_abc123.json").exists()
    assert not (tmp_path / "sess_abc123.json").exists()
    assert record is not None
    assert record["id"] == "session_abc123"
    assert list_session_ids(user_id="u1", sessions_dir=tmp_path) == ["session_abc123"]


def test_session_store_reads_legacy_sess_files_as_session_ids(tmp_path: Path) -> None:
    (tmp_path / "sess_abc123.json").write_text(
        '{"id":"sess_abc123","user_id":"u1","messages":[]}',
        encoding="utf-8",
    )

    record = read_session_record(user_id="u1", session_id="sess_abc123", sessions_dir=tmp_path)

    assert record is not None
    assert record["id"] == "session_abc123"
    assert list_session_ids(user_id="u1", sessions_dir=tmp_path) == ["session_abc123"]


def test_session_store_tracks_message_start_and_completion_times(tmp_path: Path) -> None:
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="partial",
        message_id="assistant_1",
        record_type="final_result",
        started_at="2026-07-31T18:57:51.000000",
        completed_at="2026-07-31T18:57:52.000000",
        sessions_dir=tmp_path,
    )
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="partial answer",
        message_id="assistant_1",
        record_type="final_result",
        started_at="2026-07-31T18:57:51.000000",
        completed_at="2026-07-31T18:57:55.000000",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)
    message = record["messages"][0]
    history = history_records_from_session(record or {})

    assert message["startedAt"] == "2026-07-31T18:57:51.000000"
    assert message["completedAt"] == "2026-07-31T18:57:55.000000"
    assert history[0]["time"] == "2026-07-31T18:57:55.000000"
    assert history[0]["startedAt"] == "2026-07-31T18:57:51.000000"
    assert history[0]["completedAt"] == "2026-07-31T18:57:55.000000"


def test_session_store_converts_messages_to_history_records(tmp_path: Path) -> None:
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="user",
        content="question",
        record_type="user_text",
        sessions_dir=tmp_path,
    )
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="answer",
        record_type="final_result",
        reasoning_content="first thought\nsecond thought",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)
    history = history_records_from_session(record or {})

    assert [(item["type"], item["text"]) for item in history] == [
        ("user_text", "question"),
        ("final_result", "answer"),
    ]
    assert [(item["role"], item["text"]) for item in history] == [
        ("user", "question"),
        ("assistant", "answer"),
    ]
    assert history[1]["reasoning_content"] == "first thought\nsecond thought"


def test_session_store_persists_tool_calls_and_results(tmp_path: Path) -> None:
    tool_call = {
        "id": "call_1",
        "type": "function",
        "function": {"name": "shell", "arguments": '{"command":"pwd"}'},
    }

    append_session_tool_calls(
        user_id="u1",
        session_id="session_abc",
        content="",
        tool_calls=[tool_call],
        sessions_dir=tmp_path,
    )
    append_session_tool_result(
        user_id="u1",
        session_id="session_abc",
        tool_call_id="call_1",
        tool_name="shell",
        content="D:/workspace/tasi_agents",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="session_abc", sessions_dir=tmp_path)

    assert (tmp_path / "session_abc.json").exists()
    assert record is not None
    assert record["messages"][0]["role"] == "assistant"
    assert record["messages"][0]["tool_calls"][0]["function"]["name"] == "shell"
    assert record["messages"][1]["role"] == "tool"
    assert record["messages"][1]["tool_call_id"] == "call_1"
    assert record["messages"][1]["content"] == "D:/workspace/tasi_agents"
    assert record["toolEvents"][0]["toolName"] == "shell"
    assert record["toolEvents"][0]["content"] == "D:/workspace/tasi_agents"
    assert any(event["type"] == "tool_calls" for event in record["events"])
    assert any(event["type"] == "tool_result" for event in record["events"])

    history = history_records_from_session(record)
    assert history[0]["type"] == "assistant_tool_calls"
    assert history[0]["tool_calls"][0]["function"]["name"] == "shell"
    assert history[-1]["role"] == "tool"
    assert history[-1]["name"] == "shell"
    assert history[-1]["text"] == "D:/workspace/tasi_agents"


def test_session_store_persists_metadata_prompt_usage_and_events(tmp_path: Path) -> None:
    update_session_metadata(
        user_id="u1",
        session_id="s1",
        domain="work",
        last_execution={"mode": "workspace", "workspaceDir": "D:/workspace/tasi_agents"},
        metadata={"session_type": "live_task", "live_task_id": "task_1"},
        sessions_dir=tmp_path,
    )
    append_system_prompt_history(
        user_id="u1",
        session_id="s1",
        prompt="system prompt",
        agent_name="loop_agent",
        model_name="test-model",
        source="test",
        sessions_dir=tmp_path,
    )
    update_session_usage(
        user_id="u1",
        session_id="s1",
        usage={"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        sessions_dir=tmp_path,
    )
    append_session_event(
        user_id="u1",
        session_id="s1",
        event_type="chunk",
        content="thinking",
        agent_name="loop_agent",
        chunk_type="intermediate_chunk",
        data_type="text",
        sessions_dir=tmp_path,
    )
    append_session_message(
        user_id="u1",
        session_id="s1",
        role="assistant",
        content="answer",
        reasoning_content="reasoning",
        record_type="final_result",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)

    assert record is not None
    assert record["domain"] == "work"
    assert record["lastExecution"]["workspaceDir"] == "D:/workspace/tasi_agents"
    assert record["metadata"] == {"session_type": "live_task", "live_task_id": "task_1"}
    assert record["systemPromptHistory"][0]["prompt"] == "system prompt"
    assert record["systemPromptHistory"][0]["modelName"] == "test-model"
    assert record["lastUsage"] == {
        "promptTokens": 10,
        "completionTokens": 5,
        "totalTokens": 15,
    }
    assert record["totalUsage"] == record["lastUsage"]
    assert record["events"][0]["type"] == "chunk"
    assert record["messages"][0]["reasoning_content"] == "reasoning"


def test_session_store_exposes_realtime_client_events_to_history(tmp_path: Path) -> None:
    append_session_event(
        user_id="u1",
        session_id="s1",
        event_type="realtime_client_event",
        content='{"type":"session.update"}',
        agent_name="live_model",
        data_type="realtime_client_event",
        extra={
            "direction": "client_to_server",
            "eventType": "session.update",
            "payload": {"type": "session.update", "session": {"instructions": "client instructions"}},
        },
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)
    history = history_records_from_session(record or {})

    assert history[0]["type"] == "realtime_client_event"
    assert history[0]["role"] == "event"
    assert history[0]["data_type"] == "realtime_client_event"
    assert history[0]["extra"]["eventType"] == "session.update"
    assert history[0]["extra"]["payload"]["session"]["instructions"] == "client instructions"


def test_session_store_exposes_system_prompt_history_to_frontend_records(tmp_path: Path) -> None:
    append_system_prompt_history(
        user_id="u1",
        session_id="s1",
        prompt="client instructions",
        agent_name="live_model",
        model_name="qwen-realtime",
        source="Realtime Client session.update",
        sessions_dir=tmp_path,
    )

    record = read_session_record(user_id="u1", session_id="s1", sessions_dir=tmp_path)
    history = history_records_from_session(record or {})

    assert history == [
        {
            "time": record["systemPromptHistory"][0]["createdAt"],
            "type": "system_prompt",
            "text": "client instructions",
            "role": "system",
            "data_type": "system_prompt",
            "user_id": "u1",
            "session_id": "s1",
            "agent_name": "live_model",
            "source": "Realtime Client session.update",
            "extra": {
                "historyIndex": 0,
                "modelName": "qwen-realtime",
            },
        }
    ]
