from test.test_api_security import server, login
from test.test_agent_runtime import runtime, factory, until, request, WriteTool, tool_app
from src.agent.runtime.models import RuntimeSettings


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
