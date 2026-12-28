import asyncio
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.api.sys_api import history_api
from test.test_agent_runtime import runtime
from test.test_api_security import login, server


def test_history_append_sessions_and_invalid_branches(server, runtime, monkeypatch):
    client, _, _, _ = server
    alice, bob = login(client), login(client, "bob")
    scope = {"user_id": "alice", "session_id": "review"}
    response = client.post("/history/append", headers=alice, json={
        **scope, "record_type": "user_text", "text": "Review this document",
    })
    assert response.status_code == 200, response.text
    assert "review" in client.get("/history/sessions", headers=alice, params={"user_id": "alice"}).json()["sessions"]
    result = client.get("/history/records", headers=alice, params=scope)
    assert result.status_code == 200 and any(row["text"] == "Review this document" for row in result.json()["records"])
    assert client.get("/history/records", headers=bob, params=scope).status_code == 403
    missing = {**scope, "session_id": "missing"}
    assert client.get("/history/branch_points", headers=alice, params=missing).status_code == 404
    assert client.post("/history/branch", headers=alice, json={**missing, "message_id": "absent"}).status_code == 404
    assert client.post("/history/branch", headers=alice, json={**scope, "message_id": "absent"}).status_code == 404
    points = client.get("/history/branch_points", headers=alice, params=scope).json()["points"]
    branch = client.post("/history/branch", headers=alice, json={**scope, "message_id": points[0]["id"]})
    assert branch.status_code == 200 and branch.json()["session_id"] != scope["session_id"]
    monkeypatch.setattr(history_api, "fork", Mock(side_effect=ValueError("invalid stored timestamp")))
    invalid = client.post("/history/branch", headers=alice, json={**scope, "message_id": points[0]["id"]})
    assert invalid.status_code == 400 and invalid.json()["detail"] == "Invalid branch message or timestamp"


def test_history_reports_storage_errors_without_exposing_private_details(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    payload = {"user_id": "alice", "session_id": "review"}
    for method, path, dependency, kwargs in (
        ("POST", "append", "append_history_record", {"json": {**payload, "record_type": "user_text", "text": "hello"}}),
        ("GET", "records", "load_history_records", {"params": payload}),
        ("GET", "sessions", "list_history_sessions", {"params": {"user_id": "alice"}}),
        ("DELETE", "delete", "delete_history_records", {"json": payload}),
    ):
        storage = Mock(side_effect=OSError("private storage location"))
        monkeypatch.setattr(history_api, dependency, storage)
        failed = client.request(method, f"/history/{path}", headers=headers, **kwargs)
        assert failed.status_code == 500 and "private storage location" not in failed.text
        storage.assert_called_once()
    monkeypatch.setattr(history_api, "delete_history_records", Mock(side_effect=ValueError("invalid history filter")))
    assert client.request("DELETE", "/history/delete", headers=headers, json=payload).status_code == 400


def test_history_direct_entry_points_validate_the_account_before_storage(monkeypatch):
    store = Mock()
    monkeypatch.setattr(history_api, "append_history_record", store)
    monkeypatch.setattr(history_api, "load_history_records", store)
    monkeypatch.setattr(history_api, "list_history_sessions", store)
    monkeypatch.setattr(history_api, "delete_history_records", store)
    coros = (
        history_api.append_history_api(history_api.AppendHistoryRequest(record_type="user_text", text="hello")),
        history_api.get_history_api(""),
        history_api.get_history_sessions_api(""),
        history_api.delete_history_api(history_api.DeleteHistoryRequest()),
    )
    for coro in coros:
        with pytest.raises(HTTPException, match="user_id is required") as failure:
            asyncio.run(coro)
        assert failure.value.status_code == 400
    store.assert_not_called()
