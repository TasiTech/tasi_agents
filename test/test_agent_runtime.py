import importlib
import json
import threading
import time
from types import SimpleNamespace

import pytest

from src.agent.runtime.service import RunService
from src.agent.runtime.models import RuntimeSettings
from src.agent.runtime.policy import pending_approvals, decide
from src.agent.runtime.store import RunConflict, RunCapacity
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.common.messages import AppRequestMessage


def until(function, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = function()
        if result:
            return result
        time.sleep(0.02)
    raise AssertionError("Condition did not become true")


def request(session="chat", text="hello", user="alice"):
    return AppRequestMessage(user_id=user, session_id=session, agent_name="analyst", message={"text": text})


def chunk(text):
    return json.dumps({"user_id": "alice", "session_id": "chat", "agent_name": "analyst", "chunk_message": {
        "chunk_type": "final_chunk", "data_type": "text", "content": text, "time": "now"}}) + "\n"


@pytest.fixture
def runtime(monkeypatch, tmp_path):
    from src.common.config import g_config
    from src.agent.runtime import service
    from src.agent.sandbox import service as sandbox
    from src.api.chat_api import runtime_api
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    monkeypatch.setitem(g_config, "sandbox", {"mode": "disabled"})
    monkeypatch.setattr(sandbox, "_db", lambda: SimpleNamespace(get=lambda key, default=None: default))
    result = RunService()
    monkeypatch.setattr(service, "run_service", result)
    monkeypatch.setattr(runtime_api, "run_service", result)
    yield result
    result.shutdown()
    for local in list(result.live.values()):
        local.thread.join(5)


@pytest.fixture
def factory(monkeypatch, development_tools):
    release, entered = threading.Event(), threading.Event()
    starts = []
    class App:
        def __init__(self, req):
            self.agent = SimpleNamespace(args=req.agent_args)
            starts.append(req)
        def run(self):
            yield chunk("one")
            entered.set()
            release.wait(5)
            yield chunk("two")
        def close(self):
            release.set()
    module = importlib.import_module("src.api.chat_api.interact_api.interact_chat_api")
    monkeypatch.setattr(module, "_get_app_instance", App)
    yield release, entered, starts
    release.set()


def test_disconnect_replays_events_without_starting_another_task(runtime, factory):
    release, entered, starts = factory
    row = runtime.start(request(), "once")
    assert entered.wait(3)
    subscription = runtime.stream("alice", row["id"])
    first = json.loads(next(subscription))
    subscription.close()
    assert runtime.start(request(), "once")["id"] == row["id"]
    with pytest.raises(RunConflict):
        runtime.start(request(text="different"), "once")
    release.set()
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    replay = [json.loads(line) for line in runtime.stream("alice", row["id"], first["seq"]) if line.strip()]
    assert [item["chunk"]["chunk_message"]["content"] for item in replay if item["type"] == "chunk"] == ["two"]
    assert len(starts) == 1
    with pytest.raises(KeyError):
        runtime.get("bob", row["id"])


def test_capacity_and_cancellation_before_start(runtime, factory):
    runtime.store().save_settings(RuntimeSettings(max_live_runs=1))
    runtime.store().cancel_request("alice", "cancel-first")
    with pytest.raises(RunConflict, match="cancelled"):
        runtime.start(request(), "cancel-first")
    row = runtime.start(request(), "one")
    assert factory[1].wait(3)
    with pytest.raises(RunCapacity):
        runtime.start(request(session="other"), "two")
    runtime.cancel("alice", row["id"])
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    assert runtime.get("alice", row["id"])["status"] == "cancelled"


class WriteTool(BaseTool):
    name = "send_message"
    description = "Send a message to an external service"
    parameters = {"type": "object", "properties": {"text": {"type": "string"}}}
    def __init__(self):
        self.calls = []
    async def execute(self, **kwargs):
        self.calls.append(kwargs)
        return ToolResult(success=True, content="sent")


@pytest.mark.parametrize("outcome", ["verified", "failed", "skipped"])
def test_auto_lookup_only_delivers_an_answer_after_verification(runtime, monkeypatch, development_tools, outcome):
    from src.agent.loop_agent import LoopAgent
    from src.agent.providers.llm.response import ProviderResponse

    agent = LoopAgent(user_id="alice", session_id="lookup", tools=[], args={"_route_evidence": ["web_search"]})
    monkeypatch.setattr(agent, "_generate_followup_questions", lambda *args, **kwargs: [])
    answers, executed = [], []

    def execute(call):
        executed.append(call["function"]["name"])
        return ToolResult(success=outcome == "verified", content="Source: observed temperature 12°C" if outcome == "verified" else "")

    def response(messages, **kwargs):
        answers.append(messages[-1])
        delta = {"content": "Unverified claim: 35°C"}
        reason = "stop"
        if len(answers) == 2 and outcome != "skipped":
            assert "verify the result before answering" in messages[0]["content"]
            delta = {"tool_calls": [{"id": "weather", "index": 0, "function": {
                "name": "web_search", "arguments": '{"query":"Beijing weather"}'}}]}
            reason = "tool_calls"
        elif len(answers) == 3 and outcome == "verified":
            assert "12°C" in messages[-1]["content"]
            delta = {"content": "Retrieved temperature: 12°C"}
        return iter([ProviderResponse.from_payload({"choices": [{"delta": delta, "finish_reason": reason}]})])

    monkeypatch.setattr(agent, "_call_llm", response)
    monkeypatch.setattr(agent, "_execute_tool", execute)
    parts = list(agent.generate("Check the current weather"))
    answer = "".join(part.content for part in parts if part.data_type == "text")
    assert "35°C" not in answer
    assert executed == ([] if outcome == "skipped" else ["web_search"])
    assert len(answers) == (2 if outcome == "skipped" else 3)
    assert ("12°C" in answer) if outcome == "verified" else ("核实" in answer)


def test_prompts_and_tool_reviews_only_use_the_admin_environment(runtime, monkeypatch, development_tools):
    from src.agent.base_agent import agent_runtime_args_from_config, delegated_agent_args
    from src.agent.prompt_builder import build_agent_prompt
    from src.agent.runtime.policy import tool_binding
    from src.common.config import g_config

    legacy = {"sandbox_mode": "disabled", "_sandbox_mode": "native", "sandbox_workspace_scope": "user"}
    args = {**legacy, "_agent_run_id": "run", "temperature": 0.5}
    config = {**legacy, "args": {**legacy, "deferred_tools": True}}
    assert agent_runtime_args_from_config(config, args) == {
        "deferred_tools": True, "_agent_run_id": "run", "temperature": 0.5,
    }
    assert delegated_agent_args(args) == {"_agent_run_id": "run", "temperature": 0.5}

    agent = SimpleNamespace(name="analyst", args=args)
    tool, policy = WriteTool(), RuntimeSettings()
    prompt = dict(agent_name=agent.name, agent_kind="root", instruction="Help.")
    assert "Execution sandbox is enabled" not in build_agent_prompt(**prompt)
    monkeypatch.setitem(g_config, "sandbox", {"mode": "docker", "workspace_scope": "conversation"})
    assert "Execution sandbox is enabled" in build_agent_prompt(**prompt)
    binding = tool_binding(tool, agent, policy)
    agent.args = {}
    assert tool_binding(tool, agent, policy) == binding
    monkeypatch.setitem(g_config, "sandbox", {"mode": "docker", "workspace_scope": "agent-user"})
    assert tool_binding(tool, agent, policy) != binding


def tool_app(monkeypatch, tool, twice=False):
    from src.agent.loop_agent import LoopAgent
    class App:
        def __init__(self, req):
            self.agent = object.__new__(LoopAgent)
            self.agent.user_id, self.agent.session_id, self.agent.name = req.user_id, req.session_id, "analyst"
            self.agent.args, self.agent.tools = req.agent_args, [tool]
        def run(self):
            for number in range(2 if twice else 1):
                result = self.agent._execute_tool({"function": {"name": tool.name, "arguments": json.dumps({"text": str(number), "password": "private"})}})
                yield chunk(result.content or result.error)
        def close(self):
            pass
    module = importlib.import_module("src.api.chat_api.interact_api.interact_chat_api")
    monkeypatch.setattr(module, "_get_app_instance", App)


def test_review_is_owner_bound_consumed_once_and_chat_grant_is_reused(runtime, monkeypatch, development_tools):
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes"))
    tool = WriteTool()
    tool_app(monkeypatch, tool, twice=True)
    row = runtime.start(request(), "review")
    review = until(lambda: pending_approvals("alice", "chat"))[0]
    assert review["arguments"]["password"] == "[redacted]"
    assert tool.calls == []
    assert runtime.get("alice", row["id"])["status"] == "waiting_approval"
    with pytest.raises(KeyError):
        decide("bob", review["id"], "approve")
    decide("alice", review["id"], "allow_chat")
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    assert len(tool.calls) == 2
    assert decide("alice", review["id"], "allow_chat")["status"] == "consumed"
    with pytest.raises(RunConflict):
        decide("alice", review["id"], "reject")


@pytest.mark.parametrize("decision", ["reject", "cancel", "policy_change", "expire"])
def test_review_does_not_execute_after_rejection_cancellation_or_policy_change(runtime, monkeypatch, decision, development_tools):
    runtime.store().save_settings(RuntimeSettings(approval_mode="writes"))
    tool = WriteTool()
    tool_app(monkeypatch, tool)
    row = runtime.start(request(), decision)
    review = until(lambda: pending_approvals("alice", "chat"))[0]
    if decision == "cancel":
        runtime.cancel("alice", row["id"])
    elif decision == "policy_change":
        runtime.store().save_settings(RuntimeSettings(approval_mode="writes", deny=[tool.name]))
        decide("alice", review["id"], "approve")
    elif decision == "expire":
        with runtime.store().connect() as db:
            db.execute("UPDATE approvals SET expires=0 WHERE id=?", (review["id"],))
    else:
        decide("alice", review["id"], "reject")
    until(lambda: runtime.store().get("alice", row["id"])["worker_done"])
    assert not tool.calls


def test_discovery_only_exposes_equipped_tools_and_hides_until_discovered(runtime, development_tools):
    from src.agent.runtime.discovery import ToolCatalog
    from src.agent.loop_agent import LoopAgent
    tool, other = WriteTool(), WriteTool()
    other.name = "unrelated_tool"
    catalog = ToolCatalog([tool], {"deferred_tools": True}, RuntimeSettings())
    assert [item.name for item in catalog.visible()] == ["tool_search"]
    assert catalog.discover("zzzznotinstalled", 5) == []
    assert catalog.discover("send_message", 5)[0]["name"] == "send_message"
    assert tool.name in [item.name for item in catalog.visible()]
    agent = object.__new__(LoopAgent)
    agent.args, agent.tools = {"deferred_tools": True}, [tool, other]
    agent.user_id, agent.session_id, agent.name = "alice", "chat", "analyst"
    call = {"function": {"name": tool.name, "arguments": "{}"}}
    assert "deferred" in agent._execute_tool(call).error
    found = agent._execute_tool({"function": {"name": "tool_search", "arguments": '{"query":"send_message"}'}})
    assert found.success
    assert agent._execute_tool(call).success
    assert "unrelated_tool" not in [item.name for item in agent._visible_tools()]
    sent = []
    agent.model_name, agent.tool_choices = "fake", "auto"
    agent.llm_provider = SimpleNamespace(chat_completion=lambda **kwargs: sent.append(kwargs))
    agent._call_llm([{"role": "user", "content": "continue"}])
    assert {item["function"]["name"] for item in sent[0]["tools"]} == {"tool_search", "send_message"}


def test_skill_index_uses_one_loader_and_keeps_existing_approval_identity(runtime, development_tools, tmp_path):
    from src.agent.loop_agent import LoopAgent
    from src.agent.tools.skill_tool import SkillTool

    (tmp_path / "guide.md").write_text("a specific reference", encoding="utf-8")
    skill = SkillTool(name="xlsx", description="Analyze spreadsheets", parameters={}, execution={},
                      content="skill instructions", allowed_tools=[], skill_dir=tmp_path)
    agent = object.__new__(LoopAgent)
    agent.args, agent.tools = {}, [skill]
    agent.user_id, agent.session_id, agent.name = "alice", "chat", "analyst"
    catalog = agent._tool_catalog()
    assert [item.name for item in catalog.visible()] == ["load_skill"]
    assert catalog.requested_skills("$xlsx $xlsx Analyze the report") == ["xlsx"]
    assert catalog.requested_skills("The string $xlsx appears in a script") == []

    def call(tool_name, **arguments):
        return agent._execute_tool({"function": {"name": tool_name, "arguments": json.dumps(arguments)}})

    assert "not equipped" in call("load_skill", name="other-user-skill").error
    assert "a specific reference" in call("load_skill", name="xlsx", ref_path="guide.md").content
    assert "skill instructions" in call("xlsx").content
    assert not call("load_skill", name="xlsx", ref_path="../guide.md").success
    runtime.store().save_settings(RuntimeSettings(deny=["xlsx"]))
    assert not call("load_skill", name="xlsx").success
    assert not call("xlsx").success


def test_stale_owner_is_interrupted_not_replayed(runtime, monkeypatch, factory):
    from src.agent.runtime import service
    row, _ = runtime.store().create(request(), "stale", RuntimeSettings())
    monkeypatch.setattr(service, "process_alive", lambda pid: False)
    runtime.recover(runtime.store())
    assert runtime.get("alice", row["id"])["status"] == "interrupted"
    assert factory[2] == []


def test_future_scheduled_tasks_do_not_inherit_the_current_run_identity(runtime, development_tools):
    from src.agent.loop_agent import LoopAgent
    row, _ = runtime.store().create(request(), "schedule", RuntimeSettings())
    tool = WriteTool()
    tool.name = "cron"
    agent = object.__new__(LoopAgent)
    agent.user_id, agent.session_id, agent.name = "alice", "chat", "analyst"
    agent.args, agent.tools = {"_agent_run_id": row["id"]}, [tool]
    result = agent._execute_tool({"function": {"name": "cron", "arguments": json.dumps({"agent_args": {"_agent_run_id": row["id"], "custom": "keep"}})}})
    assert result.success, result
    assert tool.calls[0]["agent_args"] == {"custom": "keep"}
