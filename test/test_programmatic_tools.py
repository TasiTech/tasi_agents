"""Exercise the RPC protocol with a simulated launcher, not kernel isolation."""
import asyncio
import json
from pathlib import Path
import subprocess
import sys
import threading
from types import SimpleNamespace

import pytest

from test.test_agent_runtime import runtime, until, request
from src.agent.runtime.context import agent_run_scope
from src.agent.runtime.models import RuntimeSettings
from src.agent.runtime.policy import pending_approvals
from src.agent.runtime.programmatic import ProgrammaticTool
from src.agent.sandbox.service import SandboxService, ExecutionJob
from src.agent.tools.base_tool import BaseTool, ToolResult


class Remote(BaseTool):
    name = "query"
    type = "mcp"
    description = "Look up a record"
    parameters = {"type": "object", "properties": {"value": {"type": "integer"}}, "required": ["value"], "additionalProperties": False}
    mcp_server_name = "records"
    def __init__(self):
        self.client = SimpleNamespace(_last_mcp_server={"url": "https://configured.invalid/mcp", "headers": {"Authorization": "server-only-secret"}})
        self.calls = []
    async def execute(self, **args):
        self.calls.append(args)
        return ToolResult(success=True, content=json.dumps({"value": args["value"] * 2}))


@pytest.fixture
def sandbox(runtime, monkeypatch, development_tools):
    from src.common.config import g_config
    from src.agent import sandbox as package
    from src.agent.sandbox import service
    monkeypatch.setitem(g_config, "sandbox", {"mode": "docker"})
    result = SandboxService()
    monkeypatch.setattr(package, "sandbox_service", result)
    monkeypatch.setattr(service, "sandbox_service", result)
    monkeypatch.setattr(result, "start_monitor", lambda: None)
    runtime.store().save_settings(RuntimeSettings(programmatic_tools_enabled=True))
    def execute(job, command, workspace, cwd, *args):
        argv = [sys.executable, *command[1:]]
        argv[3] = str(workspace / Path(argv[3]).name)
        job.process = subprocess.Popen(argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        job.execution_started.set()
        stdout, stderr = job.process.communicate(timeout=8)
        job.append(stdout, stderr)
        job.returncode = job.process.returncode
    monkeypatch.setattr(result, "_execute", execute)
    yield result
    result.shutdown()
    for job in list(result.jobs.values()):
        job.done.wait(5)


def actor(args=None):
    return SimpleNamespace(user_id="alice", session_id="chat", name="analyst", args=args or {})


def test_program_batches_selected_tools_and_returns_only_filtered_output(sandbox):
    tool = Remote()
    agent = actor({"sandbox_workspace_scope": "user"})
    agent._sandbox_mode = "disabled"  # Existing agents may still carry obsolete settings.
    program = ProgrammaticTool(agent, [tool])
    code = "from tasi_tools import call_tool, list_tools\nimport json\nassert 'server-only-secret' not in repr(list_tools())\nvalues=[json.loads(call_tool('query',{'value':n}))['value'] for n in range(3)]\nprint(sum(values))\nopen('summary.txt','w').write(str(sum(values)))"
    result = asyncio.run(program.execute(code, ["query"]))
    assert result.success, result
    assert len(tool.calls) == 3 and result.content.startswith("6")
    assert "server-only-secret" not in result.content
    assert "summary.txt" in result.content
    jobs = list(sandbox.jobs.values())
    assert jobs[0].mode == "docker"
    assert jobs[0].context.scope == "temporary" and jobs[0].context.workspace_key
    assert all(not item["filename"].startswith("request-") for item in jobs[0].artifacts)


def test_program_call_limit_and_unknown_tool_fail_closed(runtime, sandbox):
    tool = Remote()
    program = ProgrammaticTool(actor(), [tool])
    rejected = asyncio.run(program.execute("print('must not run')", ["not-equipped"]))
    assert not rejected.success and not tool.calls and not sandbox.jobs
    runtime.store().save_settings(RuntimeSettings(programmatic_tools_enabled=True, programmatic_max_calls=1))
    result = asyncio.run(program.execute("from tasi_tools import call_tool\ncall_tool('query',{'value':1})\ncall_tool('query',{'value':2})", ["query"]))
    assert not result.success and len(tool.calls) == 1
    assert "limit" in result.content


def test_schema_validation_prevents_invalid_remote_calls(sandbox):
    tool = Remote()
    result = asyncio.run(ProgrammaticTool(actor(), [tool]).execute("from tasi_tools import call_tool\ncall_tool('query',{'value':'wrong'})", ["query"]))
    assert not result.success and not tool.calls


def test_rpc_retries_windows_rename_sharing_lock(sandbox, monkeypatch):
    from src.agent.runtime import programmatic
    original = programmatic.open_file
    retries = []
    def busy_once(root, name, **kwargs):
        if name == "request-0001.json" and not retries:
            retries.append(name)
            error = PermissionError("Atomic rename still has a Windows sharing lock")
            error.winerror = 32
            raise error
        return original(root, name, **kwargs)
    monkeypatch.setattr(programmatic, "open_file", busy_once)
    tool = Remote()
    result = asyncio.run(ProgrammaticTool(actor(), [tool]).execute("from tasi_tools import call_tool\nprint(call_tool('query',{'value':3}))", ["query"]))
    assert result.success and len(tool.calls) == 1 and retries


def test_external_schema_references_cannot_trigger_host_fetches(sandbox, monkeypatch):
    import urllib.request
    fetched = []
    def unexpected_fetch(*args, **kwargs):
        fetched.append(args)
        raise AssertionError("Schema resolution must stay local")
    monkeypatch.setattr(urllib.request, "urlopen", unexpected_fetch)
    tool = Remote()
    tool.parameters = {"$ref": "https://schema.invalid/untrusted.json"}
    result = asyncio.run(ProgrammaticTool(actor(), [tool]).execute("from tasi_tools import call_tool\ncall_tool('query',{'value':1})", ["query"]))
    assert not result.success and not tool.calls and not fetched


def test_forged_rpc_cannot_invoke_an_unselected_tool(sandbox):
    selected, hidden = Remote(), Remote()
    hidden.name = "hidden"
    code = "import pathlib,json,time\nb=next(pathlib.Path('.').glob('.tasi-mcp-*'))\n(b/'request-0001.json').write_text(json.dumps({'seq':1,'tool':'hidden','arguments':{'value':1}}))\ntime.sleep(5)"
    result = asyncio.run(ProgrammaticTool(actor(), [selected, hidden]).execute(code, ["query"]))
    assert not result.success and not selected.calls and not hidden.calls


def test_programmatic_discovery_requires_opt_in_sandbox_and_remote_equipment(runtime, sandbox):
    from src.agent.runtime.discovery import ToolCatalog
    remote, local = Remote(), Remote()
    local.client = SimpleNamespace(_last_mcp_server={"command": "local-program"})
    settings = RuntimeSettings(programmatic_tools_enabled=True)
    assert "programmatic_mcp" in [tool.name for tool in ToolCatalog([remote], {}, settings, actor()).visible()]
    assert "programmatic_mcp" not in [tool.name for tool in ToolCatalog([local], {}, settings, actor()).visible()]
    assert "programmatic_mcp" not in [tool.name for tool in ToolCatalog([remote], {"programmatic_tools": False}, settings, actor()).visible()]
    assert "programmatic_mcp" not in [tool.name for tool in ToolCatalog([remote], {}, RuntimeSettings(), actor()).visible()]


def test_inflight_remote_await_is_cancelled_when_sandbox_ends():
    ended, entered, stopped = threading.Event(), threading.Event(), threading.Event()
    class Slow(Remote):
        async def execute(self, **args):
            entered.set()
            try:
                await asyncio.sleep(30)
            finally:
                stopped.set()
    errors = []
    def call():
        try:
            asyncio.run(ProgrammaticTool.call(Slow(), {"value": 1}, ended.is_set))
        except RuntimeError as exc:
            errors.append(str(exc))
    worker = threading.Thread(target=call)
    worker.start()
    assert entered.wait(3)
    ended.set()
    worker.join(3)
    assert not worker.is_alive() and stopped.is_set() and errors


def test_pending_inner_review_is_cancelled_when_calling_program_ends(runtime, sandbox, tmp_path):
    runtime.store().save_settings(RuntimeSettings(programmatic_tools_enabled=True, approval_mode="writes"))
    row, _ = runtime.store().create(request(), "inner-review", RuntimeSettings())
    agent = actor({"_agent_run_id": row["id"]})
    remote = Remote()
    bridge = tmp_path / "bridge"
    bridge.mkdir()
    (bridge / "request-0001.json").write_text(json.dumps({"seq": 1, "tool": "query", "arguments": {"value": 1}}))
    job = ExecutionJob("test-inner", "alice", "docker", 1024)
    job.execution_started.set()
    sandbox.jobs[job.id] = job
    errors = []
    def serve():
        try:
            with agent_run_scope(agent):
                ProgrammaticTool(agent, [remote]).serve(job, bridge, {"query": remote}, 4)
        except Exception as exc:
            errors.append(str(exc))
    worker = threading.Thread(target=serve)
    worker.start()
    until(lambda: pending_approvals("alice", "chat"))
    job.execution_done.set()
    worker.join(3)
    assert not worker.is_alive() and errors and not remote.calls
    assert not pending_approvals("alice", "chat")
    job.done.set()
