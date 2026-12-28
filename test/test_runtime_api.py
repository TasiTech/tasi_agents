import importlib
import threading
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from test.test_api_security import server, login
from test.test_agent_runtime import runtime, factory, until, request, WriteTool, tool_app
from src.agent.runtime.models import RuntimeSettings
from src.api.chat_api import runtime_api


def test_active_request_cancellation_and_listing_are_scoped_to_owner(server, runtime, factory):
    client, _, _, _ = server
    alice, bob = login(client), login(client, "bob")
    record = runtime.start(request(), "cancel-active")
    assert factory[1].wait(3)
    assert client.get("/chat/runs", params={"session_id": "chat"}, headers=bob).json() == {"runs": []}
    listed = client.get("/chat/runs", params={"session_id": "chat"}, headers=alice)
    assert [run["id"] for run in listed.json()["runs"]] == [record["id"]]
    assert client.post("/chat/run_requests/" + "x" * 129 + "/cancel", headers=alice).status_code == 400
    assert client.post("/chat/run_requests/cancel-active/cancel", headers=alice).json() == {"cancelled": True}
    until(lambda: runtime.get("alice", record["id"])["worker_done"])
    assert runtime.get("alice", record["id"])["status"] == "cancelled"


def test_admin_can_read_tool_policy_and_worker_requires_quota_target_to_match(server, runtime, monkeypatch):
    client, _, _, _ = server
    alice, admin = login(client), login(client, "admin")
    policy = RuntimeSettings(approval_mode="all")
    runtime.store().save_settings(policy)
    assert client.get("/chat/runtime_settings", headers=admin).json() == {"settings": policy.model_dump()}
    clear = Mock()
    monkeypatch.setattr(runtime_api, "clear_grants", clear)
    assert client.delete("/chat/tool_grants?session_id=chat&user_id=bob", headers=alice).status_code == 403
    clear.assert_not_called()
    assert client.delete("/chat/tool_grants?session_id=chat", headers=alice).json() == {"cleared": True}
    clear.assert_called_once_with("alice", "chat")
    with pytest.raises(HTTPException) as forbidden:
        runtime_api.owner()
    assert forbidden.value.status_code == 401

    endpoint = "/chat/usage/quota"
    body = {"user_id": "alice", "quota": {"daily_runs": 3}}
    monkeypatch.setenv("TASI_EXECUTION_NODE_ID", "fixture-node")
    assert client.put(endpoint, params={"user_id": "bob"}, headers=admin, json=body).status_code == 400
    assert client.put(endpoint, params={"user_id": "alice"}, headers=admin, json=body).status_code == 200


def test_runtime_reports_invalid_service_arguments_without_starting_a_job(server, runtime, monkeypatch):
    client, _, _, _ = server
    alice = login(client)
    start = Mock(side_effect=ValueError("Requested agent is disabled"))
    monkeypatch.setattr(runtime, "start", start)
    response = client.post("/chat/runs", headers=alice, json={"session_id": "chat", "message": {"text": "hello"}})
    assert response.status_code == 400 and response.json()["detail"] == "Requested agent is disabled"
    start.assert_called_once()


@pytest.mark.parametrize("sandbox_required", [False, True])
def test_run_saves_uploaded_image_and_text_in_one_turn(server, runtime, monkeypatch, sandbox_required):
    import json
    from types import SimpleNamespace

    from src.agent import vm
    from src.agent.llm_agent import LLMAgent
    from src.agent.vm import attachments
    from src.api.sys_api import doc_api
    from src.common import session_documents
    from src.common.history import load_history_records
    from src.common.messages import ChunkMessage

    client = server[0]
    catalog = {}
    database = SimpleNamespace(
        hset=lambda key, doc_id, payload: catalog.__setitem__((key, doc_id), json.loads(payload)),
        hget=lambda key, doc_id: catalog.get((key, doc_id)),
    )
    for module in (attachments, doc_api, session_documents):
        monkeypatch.setattr(module, "database_client", database)
    monkeypatch.setattr(vm, "required", lambda user_id=None: sandbox_required)
    monkeypatch.setattr(vm, "allowed_users", lambda: {"alice", "bob"})
    monkeypatch.setitem(doc_api.doc_config, "doc_store_mode", "local")

    def generate(query, history):
        image_parts = session_documents.collect_session_image_content_parts(user_id="alice", history=history)
        assert any(part["type"] == "image_url" for part in image_parts)
        yield ChunkMessage(chunk_type="final_chunk", data_type="text", time="now", content="received")

    monkeypatch.setattr(LLMAgent, "from_config", lambda cfg, **kw: SimpleNamespace(
        name=cfg["name"], generate=generate, **kw))

    alice = login(client)
    upload = client.post("/doc/upload_doc", headers=alice, data={"data": '{"user_id":"alice"}'},
                         files={"files": ("screenshot.png", b"image fixture", "image/png")})
    assert upload.status_code == 200, upload.text
    doc_id = upload.json()["doc_ids"][0]
    body = {"session_id": "attachment-chat", "agent_name": "simple", "message": {"text": "Read this"},
            "attachment_ids": [doc_id], "client_request_id": "send-with-attachment"}
    assert client.post("/chat/runs", headers=alice, json={**body, "message": {"text": " "}}).status_code == 422
    assert client.post("/chat/runs", headers=alice, json={**body, "attachment_ids": ["../other"]}).status_code == 422
    assert not load_history_records(user_id="alice", session_id="attachment-chat")

    sent = client.post("/chat/runs", headers=alice, json=body)
    assert sent.status_code == 200, sent.text
    run_id = sent.json()["id"]
    until(lambda: runtime.get("alice", run_id)["worker_done"])
    result = runtime.get("alice", run_id)
    assert result["status"] == "completed", result
    assert client.post("/chat/runs", headers=alice, json=body).json()["id"] == run_id
    records = load_history_records(user_id="alice", session_id="attachment-chat")
    turns = [record for record in records if record["role"] == "user"]
    assert [turn["text"] for turn in turns] == ["Read this"]
    assert turns[0]["extra"]["attachments"] == [
        {"doc_id": doc_id, "filename": "screenshot.png", "kind": "image", "size_bytes": len(b"image fixture")},
    ]

    foreign = client.post("/chat/runs", headers=login(client, "bob"), json=body)
    assert foreign.status_code == 200, foreign.text
    foreign_id = foreign.json()["id"]
    until(lambda: runtime.get("bob", foreign_id)["worker_done"])
    assert runtime.get("bob", foreign_id)["error"] == "Could not attach files to this conversation"
    assert not load_history_records(user_id="bob", session_id="attachment-chat")


def test_run_start_events_and_cancel_are_owner_only(server, runtime, factory):
    client, _, _, _ = server
    headers = login(client, "alice")
    body = {"session_id": "chat", "agent_name": "analyst", "client_request_id": "once", "message": {"text": "hello"}}
    response = client.post("/chat/runs", headers=headers, json=body)
    assert response.status_code == 200, response.text
    run_id = response.json()["id"]
    assert factory[1].wait(3)
    assert client.post("/chat/runs", headers=headers, json=body).json()["id"] == run_id
    foreign = login(client, "bob")
    for method, path in (("GET", f"/chat/runs/{run_id}"), ("GET", f"/chat/runs/{run_id}/events"), ("POST", f"/chat/runs/{run_id}/cancel")):
        assert client.request(method, path, headers=foreign, json={} if method == "POST" else None).status_code == 404
    assert client.get(f"/chat/runs/{run_id}?user_id=alice", headers=foreign).status_code == 403
    admin = login(client, "admin")
    assert client.get(f"/chat/runs/{run_id}?user_id=alice", headers=admin).status_code == 403
    factory[0].set()
    until(lambda: runtime.store().get("alice", run_id)["worker_done"])
    events = client.get(f"/chat/runs/{run_id}/events", headers=headers)
    assert events.status_code == 200 and '"one"' in events.text and '"two"' in events.text
    assert client.post("/chat/run_requests/early/cancel", headers=headers, json={}).status_code == 200
    assert client.post("/chat/runs", headers=headers, json={**body, "client_request_id": "early"}).status_code == 409


def test_review_policy_is_admin_only_and_decisions_cannot_be_forged(server, runtime, monkeypatch, development_tools):
    client, _, _, _ = server
    user, admin = login(client, "alice"), login(client, "admin")
    policy = RuntimeSettings(approval_mode="writes").model_dump()
    assert client.put("/chat/runtime_settings", headers=user, json={"settings": policy}).status_code == 403
    assert client.get("/chat/runtime_settings", headers=user).status_code == 403
    assert client.put("/chat/runtime_settings", headers=admin, json={"settings": policy}).status_code == 200
    tool = WriteTool()
    tool_app(monkeypatch, tool)
    row = runtime.start(request(), "review")
    review = until(lambda: client.get("/chat/approvals?session_id=chat", headers=user).json()["approvals"])[0]
    assert review["arguments"]["password"] == "[redacted]"
    assert client.post(f"/chat/approvals/{review['id']}/decision", headers=login(client, "bob"), json={"decision": "approve"}).status_code == 404
    assert client.post(f"/chat/approvals/{review['id']}/decision", headers=user, json={"decision": "approve"}).status_code == 200
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    assert len(tool.calls) == 1


def test_active_run_accepts_ordered_followups_and_keeps_the_same_session(server, runtime, monkeypatch, development_tools):
    from src.agent.llm_agent import LLMAgent
    from src.agent.providers.llm.response import ProviderResponse
    from src.agent.runtime import usage
    from src.apps.interactive_app import InteractiveApp
    from src.common.config import g_config
    from src.common.session_store import read_session_record

    monkeypatch.setitem(g_config, "llms", {"mock-model": {"vendor": "openai", "base_url": "https://model.example.test/v1"}})
    client, _, _, _ = server
    alice, bob = (login(client, name) for name in ("alice", "bob"))
    first = {"client_request_id": "followup-1", "text": "please reconsider", "agent_name": "auto"}
    second = {"client_request_id": "followup-2", "text": "also check the summary"}
    previous, continuing, finished = (threading.Event() for _ in range(3))
    starts, transcripts = [], []

    def chunk(text):
        return ProviderResponse.from_payload({"choices": [{"delta": {"content": text}}]})

    def provider(agent, *, stream, messages, **kwargs):
        assert stream
        texts = [item["content"] for item in messages if item["role"] == "user"]
        assert texts[0].startswith("CurrentTime:")
        texts[0] = texts[0].split("\n", 1)[1]
        transcripts.append(texts)
        latest = texts[-1]
        if latest == "hello":
            yield chunk("initial partial answer")
            assert previous.wait(10)
            yield chunk("superseded output")
        elif latest == first["text"]:
            yield chunk("continuing with your first question")
            assert continuing.wait(10)
        else:
            yield chunk("answer to both questions")
            assert finished.wait(10)

    def create_app(req):
        app = InteractiveApp(req, resolved_config={"agent_class": "LLMAgent", "name": "analyst", "memory": False})
        starts.append(app)
        return app

    module = importlib.import_module("src.api.chat_api.interact_api.interact_chat_api")
    monkeypatch.setattr(module, "_get_app_instance", create_app)
    monkeypatch.setattr(usage, "metered_completion", provider)
    monkeypatch.setattr(LLMAgent, "_generate_followup_questions", lambda *args, **kwargs: [])
    run = runtime.start(request(), "first")
    run_id = run["id"]
    path = f"/chat/runs/{run_id}/messages"

    def chunks():
        return [event["chunk"]["chunk_message"] for event in runtime.store().events("alice", run_id, 0)
                if event["type"] == "chunk"]

    try:
        until(lambda: any(item["content"] == "initial partial answer" for item in chunks()))
        assert client.post(path, headers=bob, json=first).status_code == 404
        assert client.post(path, headers=alice, json={**first, "agent_name": "other"}).status_code == 409
        assert client.post(path, headers=alice, json=first).status_code == 202
        assert client.post(path, headers=alice, json=first).status_code == 202
        assert client.post(path, headers=alice, json={**first, "text": "different"}).status_code == 409
        until(lambda: any(item["content"] == "continuing with your first question" for item in chunks()))
        assert not previous.is_set() and runtime.get("alice", run_id)["status"] == "running"
        assert client.post(path, headers=alice, json=second).status_code == 202
        continuing.set()
        until(lambda: any(item["content"] == "answer to both questions" for item in chunks()))
        assert not previous.is_set() and runtime.get("alice", run_id)["status"] == "running"
        assert [item["content"] for item in chunks() if item["data_type"] == "followup_turn"] == [first["text"], second["text"]]
        assert transcripts == [["hello"], ["hello", first["text"]], ["hello", first["text"], second["text"]]]
        assert len(starts) == 1
        finished.set()
        until(lambda: runtime.get("alice", run_id)["status"] == "completed")
        assert not runtime.get("alice", run_id)["worker_done"]
        saved = read_session_record(user_id="alice", session_id="chat")
        assert [item["content"] for item in saved["messages"] if item["role"] == "user"] == transcripts[-1]
        assert client.post(path, headers=alice, json={**first, "client_request_id": "late"}).status_code == 409
    finally:
        previous.set()
        continuing.set()
        finished.set()
    until(lambda: runtime.get("alice", run_id)["worker_done"])
    assert not any(item["content"] == "superseded output" for item in chunks())


def test_stopping_prevents_unstarted_followups(server, runtime, factory):
    client, _, _, _ = server
    alice = login(client, "alice")
    run = runtime.start(request(), "stop-with-followup")
    assert factory[1].wait(3)
    path = f"/chat/runs/{run['id']}"
    assert client.post(path + "/messages", headers=alice,
                       json={"client_request_id": "wait", "text": "afterward"}).status_code == 202
    assert client.post(path + "/cancel", headers=alice, json={}).status_code == 200
    until(lambda: runtime.get("alice", run["id"])["worker_done"])
    assert runtime.get("alice", run["id"])["status"] == "cancelled"
    assert len(factory[2]) == 1
    assert runtime.list("alice", "chat")[0]["pending_followups"] == [{"id": "wait", "text": "afterward"}]


def test_service_limits_apply_to_parallel_sessions_without_changing_tool_policy(server, runtime, factory):
    client, _, _, _ = server
    alice, bob, admin = (login(client, name) for name in ("alice", "bob", "admin"))
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes"))
    path = "/chat/runtime_settings/concurrency"
    limits = {"max_live_runs": 3, "max_live_runs_per_user": 2}
    assert client.patch(path, headers=alice, json={"limits": limits}).status_code == 403
    assert client.patch(path, headers=admin, json={"limits": {"max_live_runs": 0}}).status_code == 422
    response = client.patch(path, headers=admin, json={"limits": limits})
    assert response.status_code == 200, response.text
    assert response.json()["settings"]["approval_mode"] == "writes"

    def start(headers, session, request_id=None):
        return client.post("/chat/runs", headers=headers, json={
            "session_id": session, "agent_name": "analyst", "client_request_id": request_id or session,
            "message": {"text": session},
        })

    first = start(alice, "first")
    second = start(alice, "second")
    assert first.status_code == second.status_code == 200
    assert start(alice, "first", "duplicate").status_code == 409
    assert start(alice, "third").status_code == 429
    assert start(bob, "first").status_code == 200
    assert start(bob, "second").status_code == 429
    until(lambda: {(run.user_id, run.session_id) for run in factory[2]} == {
        ("alice", "first"), ("alice", "second"), ("bob", "first"),
    })
    assert runtime.get("alice", first.json()["id"])["status"] == "running"
    assert runtime.get("alice", second.json()["id"])["status"] == "running"
    factory[0].set()
