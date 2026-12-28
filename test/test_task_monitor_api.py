from unittest.mock import Mock

from src.agent.runtime import audit
from src.agent.sandbox import sandbox_service
from src.agent.sandbox.context import SandboxContext
from src.agent.sandbox.models import SandboxSettings
from src.agent.sandbox.queue import ExecutionQueue
from src.agent.sandbox.service import ExecutionJob
from src.api.chat_api import monitor_api
from test.test_agent_runtime import request, runtime
from test.test_api_security import login, server


def test_task_monitor_filters_and_audits_runs_and_requires_admin(server, runtime, monkeypatch):
    client, _, _, _ = server
    admin, alice = login(client, "admin"), login(client, "alice")
    monkeypatch.setattr(monitor_api, "run_service", runtime)
    cancel = Mock()
    monkeypatch.setattr(runtime, "cancel", cancel)
    store = runtime.store()
    first, _ = store.create(request("first", user="alice"), "first", store.settings())
    second, _ = store.create(request("second", user="bob"), "second", store.settings())
    audit.record("alice", "alice", first["id"], "tool_succeeded", "read_file")
    audit.record("bob", "bob", second["id"], "tool_failed", "search")

    route = "/chat/task_monitor"
    assert client.get(route, headers=alice).status_code == 403
    assert client.get(route, headers=admin, params={"limit": 0}).status_code == 422
    page = client.get(route, headers=admin, params={"limit": 1, "offset": 1}).json()
    assert page["total"] == 2 and [item["id"] for item in page["items"]] == [first["id"]]
    filtered = client.get(route, headers=admin, params={"account": "bob", "status": "running"}).json()
    assert filtered["total"] == 1 and filtered["items"][0]["id"] == second["id"]
    assert client.get(route, headers=admin, params={"status": "failed"}).json() == {"items": [], "total": 0}
    events = client.get(f"{route}/{first['id']}/audit", headers=admin, params={"limit": 1}).json()["events"]
    assert events[0]["event"] == "tool_succeeded" and events[0]["detail"] == "read_file"
    stats = client.get(f"{route}/tool_stats", headers=admin, params={"account": "alice"}).json()["items"]
    assert stats == [{"name": "read_file", "succeeded": 1, "failed": 0, "timed_out": 0, "blocked": 0}]

    assert client.post(f"{route}/{first['id']}/cancel", headers=alice).status_code == 403
    assert client.post(f"{route}/run-missing/cancel", headers=admin).status_code == 404
    cancel.assert_not_called()
    assert client.post(f"{route}/{first['id']}/cancel", headers=admin).json() == {"ok": True}
    cancel.assert_called_once_with("alice", first["id"], "admin")


def test_execution_node_catalog_shows_sorted_names_only_to_admin(server, monkeypatch):
    client, _, _, _ = server
    admin, alice = login(client, "admin"), login(client)
    monkeypatch.setenv("TASI_EXECUTION_NODES", '{"worker-z":"http://z.example.test","worker-a":"http://a.example.test"}')
    assert client.get("/chat/task_nodes", headers=alice).status_code == 403
    assert client.get("/chat/task_nodes", headers=admin).json() == {"nodes": ["worker-a", "worker-z"]}


def test_sandbox_task_monitor_only_cancels_active_jobs_and_classifies_failed_commands(
    server, runtime, monkeypatch, tmp_path,
):
    client, _, _, _ = server
    admin = login(client, "admin")
    monkeypatch.setattr(monitor_api, "run_service", runtime)
    queue = ExecutionQueue(tmp_path / "executions.sqlite3")
    cancel = Mock()
    monkeypatch.setattr(sandbox_service, "cancel", cancel)
    monkeypatch.setattr(sandbox_service, "recover_queue", lambda _: None)
    route = "/chat/task_monitor"
    assert client.get(route, headers=admin, params={"kind": "sandbox"}).json() == {"items": [], "total": 0}
    assert client.post(f"{route}/sbx-missing/cancel", headers=admin).status_code == 404
    monkeypatch.setattr(monitor_api, "sandbox_queue", lambda: queue)
    policy = SandboxSettings(mode="docker")
    active = ExecutionJob("sbx-active", "alice", "docker", 1024,
                          context=SandboxContext("alice", "test-session", run_id="run-linked"))
    failed = ExecutionJob("sbx-failed", "alice", "docker", 1024)
    queue.enqueue(active, tmp_path / "active", "fixture", policy)
    queue.enqueue(failed, tmp_path / "failed", "fixture", policy)
    failed.status = "failed"
    failed.returncode = 7
    queue.update(failed, finished=True)
    standalone = ExecutionJob("sbx-standalone", "alice", "docker", 1024)
    queue.enqueue(standalone, tmp_path / "standalone", "fixture", policy)
    standalone.status = "failed"
    standalone.error = "operation timed out"
    queue.update(standalone, finished=True)
    response = client.get(route, headers=admin, params={"kind": "sandbox", "status": "failed"})
    assert response.status_code == 200, response.text
    assert {item["id"]: item["failure"] for item in response.json()["items"]} == {
        failed.id: "nonzero_exit", standalone.id: "timeout",
    }

    assert client.post(f"{route}/sbx-missing/cancel", headers=admin).status_code == 404
    assert client.post(f"{route}/{failed.id}/cancel", headers=admin).json() == {"ok": True}
    cancel.assert_not_called()
    assert client.post(f"{route}/{active.id}/cancel", headers=admin).json() == {"ok": True}
    cancel.assert_called_once_with("alice", active.id)
    events = client.get(f"{route}/{active.id}/audit", headers=admin).json()["events"]
    assert events[0]["actor"] == "admin" and events[0]["owner"] == "alice"
    assert events[0]["event"] == "sandbox_cancel_requested"
    linked = client.get(f"{route}/run-linked/audit", headers=admin).json()["events"]
    assert linked[0]["detail"] == active.id and linked[0]["event"] == "sandbox_cancel_requested"

    standalone = ExecutionJob("sbx-queued", "alice", "docker", 1024)
    queue.enqueue(standalone, tmp_path / "queued", "fixture", policy)
    assert client.post(f"{route}/{standalone.id}/cancel", headers=admin).json() == {"ok": True}
    cancel.assert_called_with("alice", standalone.id)
