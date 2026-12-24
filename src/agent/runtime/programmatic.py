"""Bounded file RPC in a dedicated sandbox workspace; no credentials enter it."""
import asyncio
from dataclasses import replace
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import uuid

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.sandbox.context import current_context, SandboxContext
from src.agent.sandbox.files import open_file, artifact_text
from .context import current_run
from .policy import before_tool, canonical_name, public_arguments
from .service import run_service

BOOTSTRAP = r'''
import json, os, pathlib, sys, time, types
bridge = pathlib.Path(sys.argv[1]); definitions = json.loads(sys.argv[3]); limit = int(sys.argv[4]); seq = 0
def call_tool(name, arguments=None):
    global seq
    if name not in definitions: raise ValueError('Tool is not selected for this program')
    if seq >= limit: raise RuntimeError('Programmatic call limit reached')
    seq += 1
    payload = json.dumps({'seq':seq,'tool':name,'arguments':{} if arguments is None else arguments},ensure_ascii=False).encode()
    if len(payload)>65536: raise ValueError('Tool arguments exceed RPC limit')
    target = bridge / ('request-%04d.json'%seq)
    temporary = target.with_suffix('.tmp')
    with temporary.open('xb') as f: f.write(payload)
    os.replace(temporary,target)
    response = bridge / ('response-%04d.json'%seq)
    while True:
        try:
            with response.open('rb') as f: value=json.loads(f.read(1048577))
            break
        except FileNotFoundError: time.sleep(.02)
        except PermissionError as exc:
            if getattr(exc,'winerror',None) not in (32,33): raise
            time.sleep(.02)
    if not value.get('success'): raise RuntimeError(value.get('error') or 'MCP tool failed')
    return value.get('content','')
module=types.ModuleType('tasi_tools'); module.call_tool=call_tool; module.list_tools=lambda: definitions
sys.modules['tasi_tools']=module
exec(compile(sys.argv[2],'<programmatic_mcp>','exec'),{'__name__':'__main__'})
'''


class ProgrammaticTool(BaseTool):
    name = "programmatic_mcp"
    description = ("Run Python in an isolated temporary sandbox to batch selected equipped remote MCP tools. "
                   "Use from tasi_tools import call_tool, list_tools; call_tool(name, arguments) returns text. "
                   "Select tool names explicitly; use mcp:server:tool when names are ambiguous. Inner calls retain review policies. "
                   "Files from this conversation are restored; generated files return as artifacts.")
    parameters = {"type": "object", "properties": {
        "code": {"type": "string", "description": "Python code; print only the final filtered result"},
        "tools": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 16},
        "timeout": {"type": "integer", "minimum": 1, "maximum": 3600, "default": 120}}, "required": ["code", "tools"], "additionalProperties": False}

    def __init__(self, agent, tools):
        self.agent = agent
        self.tools = [tool for tool in tools if getattr(tool, "type", "") == "mcp" and (getattr(tool.client, "_last_mcp_server", None) or {}).get("url")]

    def select(self, names):
        if not isinstance(names, list) or not 1 <= len(names) <= 16 or any(not isinstance(name, str) for name in names):
            raise ValueError("Select between 1 and 16 equipped MCP tools")
        selected = {}
        for name in names:
            found = [tool for tool in self.tools if name in {tool.name, canonical_name(tool)}]
            if len(found) != 1:
                raise ValueError(f"Tool is unavailable or ambiguous; use mcp:server:tool: {name}")
            selected[name] = found[0]
        return selected

    def emit(self, data_type, content):
        identity = current_run.get()
        if identity:
            user, run_id = identity
            from datetime import datetime
            run_service.store().append(user, run_id, {"type": "chunk", "chunk": {
                "user_id": user, "session_id": self.agent.session_id, "agent_name": self.agent.name,
                "chunk_message": {"chunk_type": "intermediate_chunk", "data_type": data_type,
                                  "content": content, "time": datetime.now().isoformat()}}}, run_service.settings())

    @staticmethod
    async def call(tool, arguments, cancelled):
        task = asyncio.create_task(tool.execute(**arguments))
        try:
            while not task.done():
                if cancelled():
                    raise RuntimeError("Calling sandbox execution ended")
                await asyncio.wait({task}, timeout=.05)
            return await task
        finally:
            if not task.done():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    def serve(self, job, bridge, selected, max_calls):
        from src.agent.sandbox import sandbox_service
        from jsonschema import Draft202012Validator
        from referencing import Registry
        seq = 1
        cancelled = lambda: job.cancel_requested.is_set() or job.execution_done.is_set() or job.done.is_set()
        try:
            while not job.done.is_set():
                if not job.execution_started.is_set() or job.execution_done.is_set():
                    time.sleep(.02)
                    continue
                name = f"request-{seq:04d}.json"
                try:
                    with open_file(bridge, name) as stream:
                        raw = stream.read(65537)
                except FileNotFoundError:
                    time.sleep(.02)
                    continue
                except PermissionError as exc:
                    # A Windows atomic rename may retain its sharing lock
                    # briefly after the destination becomes visible.
                    if getattr(exc, "winerror", None) not in (32, 33):
                        raise
                    time.sleep(.02)
                    continue
                if len(raw) > 65536 or seq > max_calls:
                    raise ValueError("Programmatic RPC limit exceeded")
                frame = json.loads(raw)
                tool = selected.get(frame.get("tool"))
                args = frame.get("arguments")
                if frame.get("seq") != seq or tool is None or not isinstance(args, dict):
                    raise ValueError("Invalid programmatic tool request")
                Draft202012Validator(tool.parameters, registry=Registry()).validate(args)
                before_tool(self.agent, tool, args, cancelled=cancelled)
                if cancelled():
                    raise RuntimeError("Calling sandbox execution ended")
                self.emit("tool_call", "Executing tool: " + canonical_name(tool) + "\n" + json.dumps(public_arguments(args), ensure_ascii=False))
                result = asyncio.run(self.call(tool, args, cancelled))
                if cancelled():
                    break
                response = json.dumps(result.model_dump(), ensure_ascii=False).encode()
                if len(response) > 1048576:
                    raise ValueError("MCP response exceeds the 1 MiB programmatic limit")
                self.emit("tool_result", "Tool result:\n" + str(result.content or result.error or ""))
                # Publish atomically; a reader never sees a partially written response.
                temporary = f"response-{seq:04d}.tmp"
                with open_file(bridge, temporary, write=True) as stream:
                    stream.write(response)
                os.replace(bridge / temporary, bridge / f"response-{seq:04d}.json")
                seq += 1
        except Exception:
            sandbox_service.cancel(self.agent.user_id, job.id)
            raise
        return job.snapshot()

    async def execute(self, code, tools, timeout=120):
        from src.agent.sandbox import sandbox_service
        settings = run_service.settings()
        context = current_context.get() or SandboxContext(
            self.agent.user_id, self.agent.session_id, self.agent.name,
            run_id=uuid.uuid4().hex,
        )
        if not settings.programmatic_tools_enabled or not sandbox_service.enabled():
            return ToolResult(success=False, error="Enable programmatic tools and a sandbox before running MCP programs")
        token = None
        bridge = None
        workspace = None
        job = None
        try:
            if not isinstance(code, str) or len(code.encode()) > 32768:
                raise ValueError("Program code exceeds the 32 KiB limit")
            selected = self.select(tools)
            metadata = json.dumps({name: {"description": tool.description, "parameters": tool.parameters} for name, tool in selected.items()}, ensure_ascii=False)
            if len(metadata.encode()) > 32768:
                raise ValueError("Selected tool definitions exceed 32 KiB; select fewer tools")
            context = replace(context, scope="temporary", workspace_key=uuid.uuid4().hex)
            token = current_context.set(context)
            workspace = sandbox_service.workspace(self.agent.user_id)
            bridge = workspace / (".tasi-mcp-" + uuid.uuid4().hex)
            bridge.mkdir(mode=0o700)
            backend = sandbox_service.execution_settings()
            if backend.mode == "docker" and hasattr(os, "geteuid") and os.geteuid() == 0:
                os.chown(bridge, 65534, 65534)
            bridge_argument = "/workspace/" + bridge.name if backend.mode == "docker" else str(bridge)
            python = "python" if backend.mode == "docker" else sys.executable
            job = sandbox_service.start(self.agent.user_id, [python, "-c", BOOTSTRAP, bridge_argument, code, metadata, str(settings.programmatic_max_calls)], timeout=int(timeout))
            result = await asyncio.to_thread(self.serve, job, bridge, selected, settings.programmatic_max_calls)
            output = result["stdout"] + ("\nstderr:\n" + result["stderr"] if result["stderr"] else "") + artifact_text(result)
            return ToolResult(success=result["returncode"] == 0 and not result["error"], content=output, error=result["error"] or None)
        except Exception as exc:
            return ToolResult(success=False, error=str(exc))
        finally:
            if job is not None and not job.done.is_set():
                sandbox_service.cancel(self.agent.user_id, job.id)
            if token is not None:
                current_context.reset(token)
            if bridge is not None and workspace is not None and bridge.exists() and (job is None or job.done.is_set()):
                if (re.fullmatch(r"\.tasi-mcp-[a-f0-9]{32}", bridge.name) and not bridge.is_symlink() and not bridge.is_junction()
                        and bridge.resolve().parent == workspace.resolve()):
                    shutil.rmtree(bridge)
