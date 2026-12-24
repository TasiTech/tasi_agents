"""Deployment defaults, independent of developer environment and local accounts."""
import asyncio
from unittest.mock import AsyncMock

import pytest

from src.agent import vm
from src.agent.agents_manager import AgentsManager
from src.agent.sandbox import sandbox_service
from src.agent.tools.code_tool import CodeTool
from src.agent.tools.file_tools import WriteFileTool
from src.agent.tools.shell_tool import ShellTool
from src.agent.vm.routing import block_host_tools
from test.test_agent_runtime import runtime, request, until
from test.test_api_security import login, server


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for key in ("REQUIRE_VM", "ALLOW_LOCAL_EXECUTION", "VM_USERS", "VM_HOST", "VM_PORT",
                "VM_CERT", "VM_CA", "VM_KEY", "VM_WORKER", "SANDBOX_REQUIRE_ISOLATION"):
        monkeypatch.delenv("TASI_" + key, raising=False)


@pytest.mark.parametrize("require,allow", [
    (None, None), ("", ""), ("false", None), (None, "true"), ("0", "true"),
    ("false", "yes"), ("typo", "true"), ("true", "true"),
])
def test_missing_legacy_or_ambiguous_flags_fail_closed(monkeypatch, require, allow):
    if require is not None:
        monkeypatch.setenv("TASI_REQUIRE_VM", require)
    if allow is not None:
        monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", allow)
    monkeypatch.setenv("TASI_VM_WORKER", "1")
    assert vm.required() and vm.required("admin")
    assert sandbox_service.settings().mode == "vm"
    with pytest.raises(PermissionError):
        block_host_tools("admin")


def test_default_status_and_direct_tools_never_touch_host(server, runtime, tmp_path, monkeypatch):
    client = server[0]
    status = client.get("/sandbox/status", headers=login(client, "admin")).json()
    assert status["vm_required"] and status["execution_environment"] == "vm"
    assert not any(status[k] for k in ("local_dev", "vm_configured", "vm_users_enabled"))
    shell = ShellTool("admin", tmp_path)
    code = CodeTool("admin", tmp_path)
    def unexpected(*args, **kwargs):
        pytest.fail("Web host must not run chat commands")
    monkeypatch.setattr(shell, "_run_foreground", unexpected)
    monkeypatch.setattr(shell, "_start_background_process", unexpected)
    monkeypatch.setattr(code, "_create_script_file", unexpected)
    monkeypatch.setattr(sandbox_service, "start", unexpected)
    for background in (False, True):
        result = asyncio.run(shell.execute("echo test", run_in_background=background))
        assert not result.success and "VM" in result.error
    assert not asyncio.run(code.execute("print(1)")).success
    result = asyncio.run(WriteFileTool(tmp_path, tmp_path, "admin").execute("example.txt", "data"))
    assert not result.success and not (tmp_path / "example.txt").exists()


def test_missing_node_refuses_chat_but_keeps_pure_qa(server, runtime, monkeypatch):
    from src.apps import interactive_app
    client = server[0]
    headers = login(client, "admin")
    created = []
    class QA:
        def __init__(self, req, resolved_config):
            created.append(resolved_config["agent_class"])
        def run(self):
            yield "qa"
        def close(self):
            pass
    monkeypatch.setattr(interactive_app, "InteractiveApp", QA)
    monkeypatch.setattr(AgentsManager, "load_agent_config",
                        lambda self, name: {"name": name, "agent_class": name})
    body = {"session_id": "one", "message": {"text": "hello"},
            "agent_args": {"TASI_REQUIRE_VM": False, "TASI_ALLOW_LOCAL_EXECUTION": True, "role": "admin"}}
    for name in ("LLMAgent", "RAGAgent"):
        response = client.post("/chat/interact_chat", headers=headers, json=dict(body, agent_name=name))
        assert response.status_code == 200 and response.text == "qa"
    for name in ("LiveAgent", "LoopAgent", "WorkflowAgent"):
        response = client.post("/chat/interact_chat", headers=headers, json=dict(body, agent_name=name))
        assert response.status_code == 403
        assert response.json()["detail"] == "Tool execution is unavailable: VM node not configured"
    assert created == ["LLMAgent", "RAGAgent"]
    monkeypatch.setenv("TASI_VM_USERS", "admin")
    row = runtime.start(request(user="admin").model_copy(update={"agent_name": "LoopAgent"}))
    until(lambda: runtime.get("admin", row["id"])["worker_done"])
    result = runtime.get("admin", row["id"])
    assert result["status"] == "failed"
    assert result["error"] == "Tool execution is unavailable: VM node not configured"
    assert created == ["LLMAgent", "RAGAgent"]


def test_chat_availability_tracks_node_and_account_without_exposing_config(server, runtime, monkeypatch):
    from src.agent.vm import settings
    client = server[0]
    configs = {
        "simple": {"agent_class": "LLMAgent"},
        "rag": {"agent_class": "RAGAgent"},
        "hidden": {"agent_class": "LLMAgent", "hidden_from_chat": True},
        "mixed": {"agent_class": "RAGAgent", "args": {"tools": ["shell"]}},
        "loop_agent": {"agent_class": "LoopAgent"},
        "live_agent": {"agent_class": "LiveAgent"},
    }
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: configs)

    def availability(user, expected):
        response = client.get("/agent/get_agents", headers=login(client, user), params={"user_id": user})
        assert response.status_code == 200, response.text
        assert set(response.json()["agents"]) == set(configs)
        assert response.json()["chat_availability"] == {
            "tool_status": expected, "qa_agents": ["simple", "rag"],
        }
        assert "node.invalid" not in response.text and "unlisted-user" not in response.text

    availability("alice", "not_configured")
    monkeypatch.setenv("TASI_VM_HOST", "node.invalid")
    monkeypatch.setenv("TASI_VM_USERS", "alice,unlisted-user")
    availability("alice", "not_configured")
    monkeypatch.setattr(settings, "tls_state", lambda: {"ca": True, "cert": True, "key": True})
    availability("alice", "ready")
    availability("bob", "not_authorized")
    result = client.post("/chat/interact_chat", headers=login(client, "bob"),
                         json={"agent_name": "loop_agent", "message": {"text": "hello"}})
    assert result.status_code == 403
    assert result.json()["detail"] == "Tool execution is not enabled for this account"
    monkeypatch.setenv("TASI_VM_USERS", "*")
    availability("bob", "ready")
    monkeypatch.setattr(settings, "_store", lambda: None)
    availability("bob", "unavailable")


def test_missing_vm_lists_real_tool_free_chat_agents(server, runtime):
    client = server[0]
    response = client.get("/agent/get_agents", headers=login(client, "alice"), params={"user_id": "alice"})
    assert response.status_code == 200, response.text
    data = response.json()["chat_availability"]
    assert data["tool_status"] == "not_configured"
    assert set(data["qa_agents"]) == {"simple", "rag"}


def test_missing_node_background_qa_without_tool_execution(server, runtime, monkeypatch):
    from types import SimpleNamespace
    from src.agent.llm_agent import LLMAgent
    from src.common.messages import ChunkMessage

    def offline_answer(query, **kwargs):
        yield ChunkMessage(chunk_type="final_chunk", data_type="text", time="now", content="ok")

    monkeypatch.setattr(LLMAgent, "from_config", lambda cfg, **kw: SimpleNamespace(
        name=cfg["name"], generate=offline_answer, **kw))
    monkeypatch.setattr(vm, "authorize", lambda user: pytest.fail("QA should never request tool access"))
    client = server[0]
    started = client.post("/chat/runs", headers=login(client, "alice"), json={
        "session_id": "qa-only", "agent_name": "simple", "message": {"text": "hello"},
    })
    assert started.status_code == 200, started.text
    run_id = started.json()["id"]
    until(lambda: runtime.get("alice", run_id)["worker_done"])
    result = runtime.get("alice", run_id)
    assert result["status"] == "completed", result
    events = runtime.store().events("alice", run_id, 0)
    assert any(event.get("chunk", {}).get("chunk_message", {}).get("content") == "ok" for event in events)


def test_local_development_requires_server_role_and_rechecks_background_owner(server, runtime, monkeypatch, tmp_path):
    client, _, store, _ = server
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
    monkeypatch.setattr("src.agent.sandbox.docker_backend.client", lambda: None)
    assert not vm.required("admin") and vm.required("alice") and vm.required("absent")
    vm.validate_bind("127.0.0.1")
    with pytest.raises(ValueError, match="loopback"):
        vm.validate_bind("0.0.0.0")
    status = client.get("/sandbox/status", headers=login(client, "admin")).json()
    assert status["local_dev"] and not status["vm_required"] and status["execution_environment"] == "disabled"
    run = AsyncMock(return_value=(0, b"example", b""))
    monkeypatch.setattr(ShellTool, "_run_foreground", run)
    assert not asyncio.run(ShellTool("alice", tmp_path).execute("echo example")).success
    assert asyncio.run(ShellTool("admin", tmp_path).execute("echo example")).success
    run.assert_awaited_once()
    monkeypatch.setattr(AgentsManager, "load_agent_config",
                        lambda self, name: {"name": name, "agent_class": "LoopAgent"})
    body = {"session_id": "dev-chat", "message": {"text": "hello"}, "agent_name": "tool"}
    assert client.post("/chat/interact_chat", headers=login(client, "alice"), json=body).status_code == 403
    store["users"]["admin"]["role"] = "user"
    assert vm.required("admin")
    row = runtime.start(request(user="admin"))
    until(lambda: runtime.get("admin", row["id"])["worker_done"])
    assert runtime.get("admin", row["id"])["status"] == "failed"
    run.assert_awaited_once()
    store["users"]["admin"]["role"] = "admin"
    monkeypatch.setenv("TASI_VM_HOST", "node.invalid")
    assert vm.required("admin")


def test_vm_status_separates_configuration_from_connectivity(runtime, tmp_path, monkeypatch):
    monkeypatch.setenv("TASI_VM_HOST", "node.invalid")
    monkeypatch.setenv("TASI_VM_USERS", "alice,*")
    assert not vm.allowed_users() and not vm.configured()
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    for var in ("TASI_VM_CA", "TASI_VM_CERT", "TASI_VM_KEY"):
        path = tmp_path / var
        path.touch()
        monkeypatch.setenv(var, str(path))
    status = sandbox_service.status()
    assert status["vm_users_enabled"] and status["vm_configured"]
    monkeypatch.setenv("TASI_VM_PORT", "invalid")
    assert not vm.configured()


def test_local_development_rejects_unowned_cron_and_live_jobs(server, runtime, monkeypatch, tmp_path):
    from src.agent.cron.service import CronService
    from src.agent.cron.types import CronJob, CronSchedule
    from src.agent.live_agent_queue import LiveAgentQueue

    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
    monkeypatch.setattr(AgentsManager, "load_agent", lambda *a, **kw: pytest.fail("local run"))
    cron = CronService(user_id="alice", storage_dir=tmp_path / "cron")
    job = CronJob("check", "report", "hello", CronSchedule("every", every_seconds=600), "admin")
    with pytest.raises(PermissionError, match="matching user"):
        cron._run_agent_job(job)
    job.user_id = "alice"
    monkeypatch.setattr(AgentsManager, "load_agent_config",
                        lambda self, name: {"name": name, "agent_class": "LoopAgent"})
    with pytest.raises(RuntimeError, match="VM node not configured"):
        cron._run_agent_job(job)
    with pytest.raises(PermissionError, match="VM"):
        LiveAgentQueue()._run_task("alice", "old")
