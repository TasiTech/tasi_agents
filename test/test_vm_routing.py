"""Host-side admission tests. No external model or VM service is needed."""
import asyncio
import json
import sys
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from src.agent.agents_manager import AgentsManager
from src.agent.cron.service import CronService
from src.agent.cron.types import CronJob, CronSchedule
from src.agent.live_agent_queue import LiveAgentQueue
from src.agent.llm_agent import LLMAgent
from src.agent.loop_agent import LoopAgent
from src.agent.rag_agent import RAGAgent
from src.agent.tools.spawn_tool import run_spawned_task
from src.agent.vm.routing import route_chat
from src.api.chat_api.interact_api.interact_chat_api import _get_app_instance
from src.common.messages import AppRequestMessage
from test.test_agent_runtime import runtime, until
from test.test_api_security import login, server


@pytest.fixture
def strict(monkeypatch, runtime):
    from src.agent import vm
    monkeypatch.setattr(vm, "configured", lambda: True)
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    forwarded = []

    class Remote:
        agent = listener_thread = None
        run_error = ""

        def __init__(self, req, config):
            self.agent_name = req.agent_name
            forwarded.append((req, config))

        def run(self):
            yield json.dumps({"chunk_message": {"chunk_type": "final_chunk", "data_type": "text",
                                                  "content": "remote"}}) + "\n"

        def close(self):
            pass

    monkeypatch.setitem(sys.modules, "src.agent.vm.client", SimpleNamespace(RemoteApp=Remote))
    return forwarded


def request(name="loop_agent", user="alice", **options):
    return AppRequestMessage(user_id=user, agent_name=name, session_id="exam",
                             message={"text": "hello"}, **options)


def test_auto_routes_a_background_run_using_only_visible_agents(strict, runtime, monkeypatch):
    from src.agent import base_agent
    from src.agent.providers import llm
    from src.agent.runtime import usage

    configurations = {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "weather": {"name": "weather", "agent_class": "LoopAgent", "description": "Weather forecasts"},
        "loop_agent": {"name": "loop_agent", "agent_class": "LoopAgent", "tools": ["web_search", "web_fetch"]},
        "hidden": {"name": "hidden", "agent_class": "LoopAgent", "hidden_from_chat": True},
        "designer": {"name": "designer", "agent_class": "LoopAgent", "internal": True},
    }
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: configurations)
    selections = []

    def choose(agent, **kwargs):
        assert kwargs["stream"] is False and "tools" not in kwargs
        data = json.loads(kwargs["messages"][-1]["content"])
        selections.append((agent.user_id, {item["name"] for item in data["agents"]}, data["request"]))
        assert data["recent_messages"] == [{"role": "user", "content": "Earlier request"}]
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='{"intent":"web","agent":"weather"}'))])

    monkeypatch.setattr(base_agent, "resolve_model_configs_for_agent", lambda *args: {"router-model": {}})
    monkeypatch.setattr(llm, "get_llm_provider", lambda *args: object())
    monkeypatch.setattr(usage, "metered_completion", choose)
    req = AppRequestMessage(user_id="alice", session_id="auto-chat", message={"text": "Check the weather"},
                            history=[{"type": "user_text", "text": "Earlier request"},
                                     {"type": "tool_result", "text": "Tool output"}])
    run = runtime.start(req)
    until(lambda: runtime.get("alice", run["id"])["worker_done"])
    final = runtime.get("alice", run["id"])
    assert final["status"] == "completed" and final["agent_name"] == "weather"
    assert selections == [("alice", {"loop_agent", "weather"}, "Check the weather")]
    forwarded, config = strict[0]
    assert forwarded.session_id == "auto-chat" and forwarded.agent_name == "weather"
    assert config is configurations["weather"]
    assert forwarded.agent_args["_route_evidence"] == ["web_fetch", "web_search"]


@pytest.mark.parametrize("query, name, evidence", [
    ("你好", "simple", set()),
    ("什么是 Docker 容器？", "simple", set()),
    ("如何查天气预报？", "simple", set()),
    ("翻译：今天要联网查天气", "simple", set()),
    ("查一下北京明天的天气", "loop_agent", {"web_fetch", "web_search"}),
    ("最新的 Python 版本是多少？", "loop_agent", {"web_fetch", "web_search"}),
    ("获取本机 CPU、内存信息", "loop_agent", {"shell"}),
    ("检查当前工作区的日志", "loop_agent", {"shell"}),
    ("从知识库查询报销制度", "rag", set()),
    ("运行测试脚本", "loop_agent", {"shell"}),
])
def test_auto_fast_paths_do_not_need_router_model(strict, monkeypatch, query, name, evidence):
    from src.agent import chat_routing
    from src.apps.interactive_app import InteractiveApp

    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "rag": {"name": "rag", "agent_class": "RAGAgent", "knowledge_base_only": False},
        "loop_agent": {"name": "loop_agent", "agent_class": "LoopAgent", "tools": ["web_search", "web_fetch", "shell"]},
        "workflow_agent": {"name": "workflow_agent", "agent_class": "WorkflowAgent"},
    })
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *args: pytest.fail("clear requests need no classifier"))

    def local_app(self, req, **kwargs):
        self.agent_name = req.agent_name
        self.request = req

    monkeypatch.setattr(InteractiveApp, "__init__", local_app)
    req = request("auto")
    req.message.text = query
    app = route_chat(req)
    assert app.agent_name == name
    if evidence:
        assert set(strict[0][0].agent_args["_route_evidence"]) == evidence
    elif name == "rag":
        assert app.request.agent_args["knowledge_base_only"] is True
    else:
        assert app.request.agent_args["_route_direct"] is True


def test_auto_checks_model_pick_against_required_capabilities(strict, monkeypatch):
    from src.agent import chat_routing, vm

    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "loop_agent": {"name": "loop_agent", "agent_class": "LoopAgent", "tools": ["shell"]},
        "research": {"name": "research", "agent_class": "LoopAgent", "tools": ["web_search"]},
    })
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *args: {"intent": "web", "agent": "simple"})
    req = request("auto")
    req.message.text = "明天呢？"
    assert route_chat(req).agent_name == "research"
    assert strict[0][0].agent_args["_route_evidence"] == ["web_search"]

    monkeypatch.setattr(vm, "configured", lambda: False)
    req.message.text = "查一下北京明天的天气"
    with pytest.raises(PermissionError, match="VM node not configured"):
        route_chat(req)
    assert len(strict) == 1


def test_auto_reports_missing_lookup_tool(strict, monkeypatch, runtime):
    from src.agent.runtime.models import RuntimeSettings

    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "loop_agent": {"name": "loop_agent", "agent_class": "LoopAgent", "tools": ["web_search"]},
    })
    runtime.store().save_settings(RuntimeSettings(deny=["web_search"]))
    req = request("auto")
    req.message.text = "帮我联网查一下"
    with pytest.raises(ValueError, match="required tool action"):
        route_chat(req)
    assert not strict


def test_auto_keeps_qa_available_when_tools_are_unavailable(strict, monkeypatch):
    from src.agent import chat_routing, vm
    from src.apps.interactive_app import InteractiveApp

    monkeypatch.setattr(vm, "configured", lambda: False)
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "weather": {"name": "weather", "agent_class": "LoopAgent"},
    })
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *a: pytest.fail("only one candidate"))
    monkeypatch.setattr(InteractiveApp, "__init__", lambda self, req, **kwargs: setattr(self, "agent_name", req.agent_name))
    assert route_chat(request("auto")).agent_name == "simple"
    assert not strict


def test_auto_uses_matching_workflow_and_falls_back_after_invalid_selection(strict, monkeypatch):
    from src.agent import chat_routing

    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "loop_agent": {"name": "loop_agent", "agent_class": "LoopAgent"},
        "research": {"name": "research", "agent_class": "LoopAgent", "tools": ["web_fetch"]},
        "expense_review": {"name": "expense_review", "agent_class": "WorkflowAgent", "description": "Review expense claims"},
    })
    req = request("auto")
    req.message.text = "帮我走报销单审核流程"
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *a: {"intent": "specialist", "agent": "expense_review"})
    assert route_chat(req).agent_name == "expense_review"
    req.message.text = "帮我联网查一下北京明天天气"
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *a: {})
    assert route_chat(req).agent_name == "loop_agent"


def test_auto_mention_uses_exact_agent_and_preserves_session(strict, monkeypatch):
    from src.agent import chat_routing

    monkeypatch.setattr(chat_routing, "_model_selection", lambda *a: pytest.fail("explicit agent was routed"))
    monkeypatch.setattr(AgentsManager, "load_agent_config", lambda self, name: {"agent_class": "LoopAgent", "name": name})
    req = request("auto")
    req.message.text = '@"Research Team" compare these documents'
    route_chat(req)
    forwarded, config = strict[0]
    assert forwarded.agent_name == config["name"] == "Research Team"
    assert forwarded.message.text == "compare these documents"
    assert forwarded.session_id == req.session_id

    req.agent_name = "loop_agent"
    route_chat(req)
    assert strict[1][0].agent_name == "loop_agent"


def test_auto_voice_routes_recognized_text(strict, monkeypatch):
    from src.agent import chat_routing
    from src.apps.turn_speech import TurnSpeech

    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {
        "simple": {"name": "simple", "agent_class": "LLMAgent"},
        "weather": {"name": "weather", "agent_class": "LoopAgent"},
    })
    monkeypatch.setattr(TurnSpeech, "transcribe", lambda self, audio: "Check the weather")
    monkeypatch.setattr(chat_routing, "_model_selection", lambda *args: pytest.fail("only one weather candidate"))
    req = AppRequestMessage(user_id="alice", message={"audio": "recorded"})
    app = route_chat(req)
    assert not strict
    transcript, reply = map(json.loads, app.run())
    forwarded, _ = strict[0]
    assert transcript["agent_name"] == "asr" and transcript["session_id"] == forwarded.session_id
    assert forwarded.agent_name == "weather" and forwarded.message.text == "Check the weather"
    assert forwarded.message.audio is None and reply["chunk_message"]["content"] == "remote"
    assert app.agent_name == "weather"
    app.close()


@pytest.mark.parametrize("name,kind", [
    ("root_agent", "LoopAgent"), ("live_agent", "LiveAgent"), ("workflow_agent", "WorkflowAgent"),
])
def test_direct_turn_resolves_server_agent_without_local_instantiation(strict, monkeypatch, name, kind):
    monkeypatch.setattr(AgentsManager, "create_agent", lambda *a, **kw: pytest.fail("created host Agent"))
    app = _get_app_instance(request(name, agent_args={
        "_agent_run_id": "client-id", "agent_class": "LLMAgent", "sandbox_mode": "disabled",
        "model": "arbitrary", "language": "Chinese", "tools": ["ALL"], "workflow": {"nodes": []},
    }))
    assert "remote" in next(app.run())
    req, config = strict[0]
    assert config["agent_class"] == kind
    assert req.agent_args == {"language": "Chinese"}


@pytest.mark.parametrize("name,implementation", [("simple", LLMAgent), ("rag", RAGAgent)])
def test_pure_builtins_do_not_start_vm_and_use_one_snapshot(strict, monkeypatch, name, implementation):
    monkeypatch.delenv("TASI_VM_USERS")
    original = AgentsManager.load_agent_config
    reads = []

    def resolve(manager, requested):
        reads.append(requested)
        return original(manager, requested)

    monkeypatch.setattr(AgentsManager, "load_agent_config", resolve)
    monkeypatch.setattr(implementation, "from_config", lambda cfg, **kw: SimpleNamespace(**kw))
    monkeypatch.setattr("src.apps.interactive_app.InteractiveApp._persist_session_metadata", lambda self: None)
    app = _get_app_instance(request(name, agent_args={"tools": ["python"], "llm_model_name": "not-selected"}))
    assert app.agent.user_id == "alice" and app.agent.args == {}
    assert not strict and reads == [name]
    app.close()


def test_unknown_or_mixed_capabilities_are_rejected(strict, monkeypatch):
    with pytest.raises(PermissionError):
        route_chat(request(user="bob"))
    with pytest.raises(PermissionError):
        route_chat(request("live_model"))
    with pytest.raises(ValueError):
        route_chat(request("simple", queue_live_task=True), run_id="background")
    with pytest.raises(ValueError):
        route_chat(request("live_agent", queue_live_task=True))
    for capability in ({"tools": ["shell"]}, {"args": {"sub_agents": ["other"]}}, {"workflow": {"start": 1}}):
        config = {"agent_class": "RAGAgent", **capability}
        monkeypatch.setattr(AgentsManager, "load_agent_config", lambda self, name: config)
        with pytest.raises(PermissionError):
            route_chat(request("rag"))
        with pytest.raises(PermissionError):
            AgentsManager.create_agent(config, "alice", "s", {})
    monkeypatch.setattr(AgentsManager, "load_agent_config", lambda self, name: {"agent_class": "Unknown"})
    with pytest.raises(ValueError):
        route_chat(request())
    assert not strict


def test_http_direct_and_live_share_vm_boundary_and_use_platform_identity(strict, runtime, server):
    client = server[0]
    headers = login(client, "alice")
    body = {"session_id": "s", "agent_name": "live_agent", "message": {"text": "hello"},
            "agent_args": {"_agent_run_id": "spoofed", "tools": ["shell"], "agent_class": "LLMAgent"}}
    direct = client.post("/chat/interact_chat", headers=headers, json=body)
    assert direct.status_code == 200 and "remote" in direct.text
    assert strict[0][0].agent_args == {} and strict[0][0].user_id == "alice"
    started = client.post("/chat/runs", headers=headers, json={**body, "queue_live_task": True})
    assert started.status_code == 200, started.text
    run_id = started.json()["id"]
    until(lambda: runtime.get("alice", run_id)["worker_done"])
    assert runtime.get("alice", run_id)["status"] == "completed"
    assert strict[1][0].agent_args == {"_agent_run_id": run_id}
    assert strict[1][0].queue_live_task
    assert client.post("/chat/interact_chat", headers=login(client, "bob"), json=body).status_code == 403
    assert len(strict) == 2


def test_vm_outage_never_falls_back(strict, runtime, monkeypatch):
    def unavailable(*args):
        raise RuntimeError("VM unavailable")

    monkeypatch.setattr(sys.modules["src.agent.vm.client"], "RemoteApp", unavailable)
    monkeypatch.setattr(AgentsManager, "create_agent", lambda *a, **kw: pytest.fail("host fallback"))
    with pytest.raises(RuntimeError, match="VM unavailable"):
        _get_app_instance(request())
    row = runtime.start(request())
    until(lambda: runtime.get("alice", row["id"])["worker_done"])
    assert runtime.get("alice", row["id"])["status"] == "failed"
    assert not strict


def test_cron_uses_vm_chat_and_rejects_unowned_tasks(strict, tmp_path):
    service = CronService(user_id="alice", storage_dir=tmp_path / "cron")
    job = CronJob("job", "report", "hello", CronSchedule("every", every_seconds=600), "alice")
    assert service._run_agent_job(job) == "remote"
    assert strict[0][0].session_id == "cron_job"
    job.user_id = "bob"
    with pytest.raises(PermissionError):
        service._run_agent_job(job)


def test_legacy_tool_workers_and_factories_are_not_available_on_platform(strict, tmp_path):
    from src.agent.tools.skills_manager import SkillsManager
    from src.agent.tools.tools_manager import ToolsManager

    queue = LiveAgentQueue()
    with pytest.raises(PermissionError):
        queue.enqueue(user_id="alice", session_id="s", task="report")
    with pytest.raises(PermissionError):
        queue._run_task("alice", "old-task")
    assert not queue._workers_started
    with pytest.raises(PermissionError):
        run_spawned_task(tmp_path / "not-read.json")
    with pytest.raises(PermissionError):
        AgentsManager("alice").load_agent("loop_agent", "alice", "s", {})
    with pytest.raises(PermissionError):
        LoopAgent.from_config({})
    tools = SimpleNamespace(default_tools_dir=tmp_path / "builtin", workspace_tools_dir=tmp_path / "tools")
    assert ToolsManager._iter_tool_dirs(tools) == [tools.default_tools_dir]
    assert SkillsManager._install_skill_dependencies(None, tmp_path)["installed_pip_packages"] == []


def test_realtime_client_tools_and_platform_parsers_are_blocked(strict):
    from unittest.mock import AsyncMock
    from src.api.sys_api import agent_api, kb_api
    from src.apps.gpt_realtime_app import GptRealtimeApp

    realtime = SimpleNamespace(_send_error=AsyncMock())
    asyncio.run(GptRealtimeApp._handle_session_update(realtime, {"session": {"tools": [{"name": "example"}]}}))
    asyncio.run(GptRealtimeApp._handle_function_call_output_item(realtime, {}, {}))
    assert realtime._send_error.await_count == 2
    for endpoint in (agent_api.generate_workflow_api, kb_api.knowledge_add):
        with pytest.raises(HTTPException) as denied:
            asyncio.run(endpoint(None))
        assert denied.value.status_code == 403


def test_vm_upload_authorization_and_metadata_binding_without_parsing(strict, server, monkeypatch):
    import base64
    from src.agent.vm import attachments
    from src.agent.vm.transfer import PlatformFiles
    from src.api.sys_api import doc_api
    from src.common.history import load_history_records

    client = server[0]
    catalog = {}
    monkeypatch.setitem(doc_api.doc_config, "doc_store_mode", "local")
    monkeypatch.setattr(attachments, "database_client", SimpleNamespace(
        hset=lambda key, doc_id, payload: catalog.__setitem__((key, doc_id), json.loads(payload)),
        hget=lambda key, doc_id: catalog.get((key, doc_id))))
    monkeypatch.setattr(doc_api, "add_docs_to_session_context", lambda **kw: pytest.fail("host document parser"))

    def upload(user, data):
        return client.post("/doc/upload_doc", headers=login(client, user), data={"data": "{}"},
                           files={"files": ("research.pdf", data, "application/pdf")})

    assert upload("bob", b"disabled").status_code == 403
    initial = upload("alice", b"first")
    assert initial.status_code == 200, initial.text
    doc_id = initial.json()["doc_ids"][0]
    other = upload("alice", b"second").json()["doc_ids"][0]
    original = catalog["documents_alice", doc_id]
    assert original["doc_location"] != catalog["documents_alice", other]["doc_location"]
    body = {"session_id": "chat", "doc_ids": [doc_id],
            "attachments": [{"doc_id": other, "filename": "ignored.txt", "path": "forged"}]}
    assert client.post("/doc/session_context_add", headers=login(client, "bob"), json=body).status_code == 403
    headers = login(client)
    assert client.post("/doc/session_context_add", headers=headers,
                       json={**body, "doc_ids": ["missing"]}).status_code == 404
    response = client.post("/doc/session_context_add", headers=headers, json=body)
    assert response.status_code == 200, response.text
    assert response.json()["docs"][0]["char_count"] == 0
    history = load_history_records(user_id="alice", session_id="chat")
    assert history[-1]["extra"]["doc_ids"] == [doc_id]
    assert "forged" not in str(history) and "first" not in str(history)
    with PlatformFiles("alice", "chat", "one") as files:
        items = list(files.inputs())
        assert len(items) == 1 and base64.b64decode(items[0]["data"]) == b"first"
    with PlatformFiles("alice", "other", "two") as files:
        assert not list(files.inputs())
    for change in ({"user_id": "bob"}, {"doc_id": other}, {"doc_location": "wrong"},
                   {"sha256": "0" * 64}):
        catalog["documents_alice", doc_id] = {**original, **change}
        with PlatformFiles("alice", "chat", "three") as files:
            assert not list(files.inputs())
    del catalog["documents_alice", doc_id]
    with PlatformFiles("alice", "chat", "four") as files:
        assert not list(files.inputs())


@pytest.mark.parametrize("name", ["workflow_agent", "loop_agent", "live_agent"])
def test_web_chat_uses_saved_configuration_and_vm_only(name, server, strict, monkeypatch):
    from src.agent import vm

    client, _, _, _ = server
    publish = client.post("/chat/publication", headers=login(client), json={"agent_name": name})
    assert publish.status_code == 200
    auth = {"Authorization": "Bearer " + publish.json()["token"]}
    client.cookies.clear()
    monkeypatch.setattr(AgentsManager, "create_agent", lambda *a, **kw: pytest.fail("created host Agent"))
    result = client.post("/chat/embed", json={"message": "hello"}, headers=auth)
    assert result.status_code == 200 and json.loads(result.text.splitlines()[0]) == {"text": "remote"}
    request, config = strict[0]
    assert config["memory"] is False and request.user_id == "alice" and request.agent_name == name
    assert request.session_id.startswith("session_web_") and request.agent_args == {}
    monkeypatch.setattr(vm, "configured", lambda: False)
    assert client.post("/chat/embed", json={"message": "hello"}, headers=auth).status_code == 503
    assert len(strict) == 1


def test_web_chat_simple_stream_and_error_filter(server, strict, monkeypatch):
    from src.common.messages import ChunkMessage

    class Stub:
        name = "simple"
        args = {}
        user_id = "alice"

        def generate(self, query, history):
            text = "answer" if query == "question" else "Error processing response: private details"
            yield ChunkMessage(chunk_type="final_chunk", data_type="text", content=text, time="now")

        def close(self):
            pass

    monkeypatch.setattr(LLMAgent, "from_config", lambda config, **kwargs: Stub())
    client, _, _, _ = server
    publish = client.post("/chat/publication", headers=login(client), json={"agent_name": "simple"})
    auth = {"Authorization": "Bearer " + publish.json()["token"]}
    client.cookies.clear()
    result = client.post("/chat/embed", json={"message": "question"}, headers=auth)
    assert result.status_code == 200 and json.loads(result.text.splitlines()[0]) == {"text": "answer"}
    failure = client.post("/chat/embed", json={"message": "error"}, headers=auth)
    assert failure.json() == {"error": "reply_failed"}
    assert not strict
