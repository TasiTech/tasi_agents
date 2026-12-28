import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.api.chat_api import web_embed
from src.common.messages import AppRequestMessage
from test.test_api_security import login, server, web_target


def test_publication_handles_storage_unavailable_and_rotates_when_configuration_changes(server, web_target, monkeypatch):
    client, database, _, _ = server
    headers = login(client)
    config, _ = web_target
    target = {"agent_name": "help"}
    path = "/chat/publication"
    save = database.set

    def cannot_create(key, value, **options):
        return False if key.startswith(web_embed.PREFIX) else save(key, value, **options)

    monkeypatch.setattr(database, "set", cannot_create)
    assert client.post(path, headers=headers, json=target).status_code == 503
    monkeypatch.setattr(database, "set", save)
    first = client.post(path, headers=headers, json=target).json()["token"]
    config["instruction"] = "published revision"
    second = client.post(path, headers=headers, json=target).json()["token"]
    assert first != second
    monkeypatch.setattr(database, "delete", Mock(return_value=False))
    assert client.request("DELETE", path, headers=headers, json=target).status_code == 503
    config["agent_class"] = "UnsupportedAgent"
    assert client.post(path, headers=headers, json=target).status_code == 400
    monkeypatch.setattr(web_embed.AgentsManager, "load_agent_config", Mock(side_effect=OSError("internal path")))
    failure = client.post(path, headers=headers, json=target)
    assert failure.status_code == 400 and "internal path" not in failure.text


def test_embed_uses_only_configured_knowledge_and_handles_runtime_creation_failure(server, web_target, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    config, calls = web_target
    config.update(agent_class="RAGAgent", args={"kb_ids": ["approved-handbook"]})
    token = client.post("/chat/publication", headers=headers, json={"agent_name": "help"}).json()["token"]
    visitor = {"Authorization": "Bearer " + token}
    payload = {"message": "What does the handbook say?"}
    assert client.post("/chat/embed", headers=visitor, json=payload).status_code == 200
    assert calls[0][1]["args"] == {"kb_ids": ["approved-handbook"], "memory": False}
    for configured in ({"kb_id": "handbook"}, {"kb_ids": ["handbook"]}):
        selected = web_embed._web_config({"agent_class": "LoopAgent", "use_knowledge_base": True, **configured})
        assert selected["use_knowledge_base"] is True
    route = Mock(side_effect=OSError("private socket"))
    monkeypatch.setattr(web_embed, "route_chat", route)
    failed = client.post("/chat/embed", headers=visitor, json=payload)
    assert failed.status_code == 503 and "private socket" not in failed.text
    route.assert_called_once()
    with pytest.raises(HTTPException) as missing:
        web_embed.chat(web_embed.VisitorMessage(message="hello"))
    assert missing.value.status_code == 401


@pytest.mark.parametrize(("content", "store_ok", "answer"), [
    ("", True, []),
    ("LLM request failed: provider details", True, []),
    ("partial answer", False, [{"text": "partial answer"}]),
])
def test_embed_closes_failed_streams_and_does_not_mark_them_completed(server, monkeypatch, content, store_ok, answer):
    _, database, _, _ = server
    save = Mock(return_value=store_ok)
    monkeypatch.setattr(database, "set", save)
    frame = json.dumps({"chunk_message": {"chunk_type": "final_chunk", "data_type": "text", "content": content}})
    app = SimpleNamespace(run=lambda: iter([frame]), close=Mock())
    request = AppRequestMessage(user_id="alice", session_id="fixture", agent_name="help",
                                message={"text": "test"}, history=[])
    events = [json.loads(line) for line in web_embed._events(app, request, "fixture", "fixture-key")]
    assert events == [*answer, {"error": "reply_failed"}]
    app.close.assert_called_once()
    assert save.call_count == int(bool(answer))
