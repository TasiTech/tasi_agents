import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.agent.live_agent import LiveAgent
from src.agent.live_agent_queue import LiveAgentQueue
from src.agent.runtime.models import RuntimeSettings
from src.agent.tools.live_task_queue_tool import LiveTaskQueueTool
from src.common.messages import ChunkMessage
from test.test_agent_runtime import runtime, until
from test.test_api_security import login, server

pytestmark = pytest.mark.usefixtures("development_tools")


def test_live_task_is_queued_once_after_approval_and_listed_by_session(server, runtime, monkeypatch):
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes", deferred_tools_enabled=True))
    queue = LiveAgentQueue(worker_count=1)
    worker_calls = []

    class FrontManager:
        def __init__(self, user_id):
            pass

        def load_agent(self, *, agent_name, user_id, session_id, args):
            agent = object.__new__(LiveAgent)
            agent.name, agent.user_id, agent.session_id = agent_name, user_id, session_id
            agent.args = {**args, "loop_agent_name": "worker", "deferred_tools": True}
            agent.tools = [LiveTaskQueueTool(user_id)]
            return agent

    class Worker:
        name, user_id = "worker", "alice"

        def generate(self, query, history):
            worker_calls.append((query, history))
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content="Report ready", time="now")

        async def close(self):
            pass

    class WorkerManager:
        def __init__(self, user_id):
            pass

        def load_agent(self, *, agent_name, user_id, session_id, args):
            assert (agent_name, user_id) == ("worker", "alice")
            return Worker()

    monkeypatch.setattr("src.apps.interactive_app.AgentsManager", FrontManager)
    monkeypatch.setattr("src.agent.live_agent_queue.AgentsManager", WorkerManager)
    monkeypatch.setattr("src.agent.runtime.policy.run_service", runtime)
    monkeypatch.setattr("src.agent.tools.live_task_queue_tool.live_agent_queue", queue)
    monkeypatch.setattr("src.api.sys_api.tasks_api.live_agent_queue", queue)

    client, _, _, _ = server
    alice = login(client)
    bob = login(client, "bob")
    session_id = "session_live"
    history = [{"role": "user", "content": "Use the last report."}]
    body = {
        "session_id": session_id,
        "agent_name": "live_agent",
        "message": {"text": "Prepare the report"},
        "history": history,
        "queue_live_task": True,
        "client_request_id": "submit-live-once",
    }

    def tasks(session=session_id, user="alice", headers=alice):
        response = client.get("/tasks/live_queue", headers=headers, params={"session_id": session, "user_id": user})
        assert response.status_code == 200, response.text
        return response.json()["tasks"]

    started = client.post("/chat/runs", headers=alice, json=body)
    assert started.status_code == 200, started.text
    run_id = started.json()["id"]
    approval = until(lambda: client.get("/chat/approvals", headers=alice, params={"session_id": session_id}).json()["approvals"])[0]
    assert approval["tool"] == "live_task_queue"
    assert tasks() == []
    assert worker_calls == []

    decision = client.post(f"/chat/approvals/{approval['id']}/decision", headers=alice, json={"decision": "approve"})
    assert decision.status_code == 200, decision.text
    streamed = client.get(f"/chat/runs/{run_id}/events", headers=alice)
    assert streamed.status_code == 200, streamed.text
    events = [json.loads(line) for line in streamed.text.splitlines() if line.strip()]
    assert events[-1]["status"] == "completed"
    assert any("已为您提交" in event["chunk"]["chunk_message"]["content"] for event in events if event["type"] == "chunk")
    completed = until(lambda: [task for task in tasks() if task["status"] == "completed"])[0]
    assert completed["result"] == "Report ready"
    assert completed["parent_session_id"] == session_id
    assert completed["session_id"] != session_id
    assert tasks(session="sess_live") == [completed]
    assert tasks(session="session_other") == []
    assert tasks(user="bob", headers=bob) == []
    assert worker_calls == [("Prepare the report", history)]
    assert client.post("/chat/runs", headers=alice, json=body).json()["id"] == run_id
    assert client.post("/chat/runs", headers=alice, json={**body, "queue_live_task": False}).status_code == 409
    assert tasks() == [completed]
    assert client.post("/chat/runs", headers=alice, json={**body, "message": {"text": " "}}).status_code == 422
    assert client.post("/chat/runs", headers=alice, json={**body, "message": {"text": "Inspect it", "image": "image"}}).status_code == 422


def test_multiple_queue_workers_cannot_claim_the_same_task(runtime):
    first, second = LiveAgentQueue(), LiveAgentQueue()
    state_path = first._state_path("alice", "pending-task")
    state_path.parent.mkdir(parents=True)
    state_path.write_text('{"status": "queued"}', encoding="utf-8")

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda queue: queue._claim(state_path), (first, second)))

    assert [state["status"] for state in results if state is not None] == ["running"]


def test_live_queue_drops_old_execution_settings_when_writing_and_claiming(runtime, monkeypatch):
    queue = LiveAgentQueue()
    monkeypatch.setattr(queue, "start", lambda: None)
    args = {"sandbox_mode": "disabled", "sandbox_workspace_scope": "user", "temperature": 0.25}
    task = queue.enqueue(user_id="alice", session_id="chat", task="Report", agent_args=args)
    path = queue._state_path("alice", task["task_id"])
    state = json.loads(path.read_text(encoding="utf-8"))
    assert "sandbox_mode" not in state
    assert state["agent_args"] == {"temperature": 0.25, "live_task_id": task["task_id"], "live_queue_depth": 1}
    state.update(sandbox_mode="native", agent_args=args)
    path.write_text(json.dumps(state), encoding="utf-8")
    claimed = queue._claim(path)
    assert "sandbox_mode" not in claimed
    assert claimed["agent_args"] == {"temperature": 0.25}
