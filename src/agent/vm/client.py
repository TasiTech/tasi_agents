"""Platform side of one authenticated VM run. All authority stays on this side."""
import base64
import dataclasses
import json
import logging
import re
import socket
import sqlite3
import threading
import time
import uuid
from contextlib import closing
from types import SimpleNamespace

from src.agent.runtime import audit, recovery, usage
from src.agent.runtime.context import current_run
from src.agent.runtime.policy import _review_tool, action, canonical_name
from src.agent.runtime.store import RunCapacity
from src.common.messages import AppResponseMessage, ChunkMessage
from src.common.citations import annotate_used_citations, citation_source_links, merge_citations
from src.common.session_store import append_session_event, append_session_message, now_iso
from src.agent.runtime.steering import SteeringUpdate, steered_stream
from . import authorize, docker_execution, settings, wire
from .model_stream import ModelRequestFailed, TurnStream
from .mcp_catalog import approved_connection, saved_tools
from .tool_catalog import tool_names

_LOG = logging.getLogger(__name__)
_IMAGE_PREPARATION = threading.Lock()
TOOLS = tool_names()
TYPES = {"LoopAgent", "LiveAgent", "WorkflowAgent"}
MAX_MODEL_CALLS = 50
MAX_TOOL_CALLS = 100
_SKILL_DIRS = {"scripts", "references", "assets", "library", "templates", "ooxml"}
_SKILL_IGNORED_DIRS = {"node_modules", "__pycache__", "venv", "env"}
_SKILL_TOTAL = 4 * 1024**2
_SKILL_TEXT = {".md", ".txt", ".py", ".js", ".mjs", ".sh", ".json", ".yaml", ".yml",
               ".csv", ".tsv", ".toml", ".html", ".css", ".xml", ".xsd", ".svg"}
_SKILL_BINARY = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".docx", ".pptx", ".xlsx", ".gz", ".zip"}
DISPLAY_TYPES = {
    "intermediate_chunk": {"reasoning_content", "tool_call", "tool_result", "workflow_status",
                           "workflow_output", "text", "citations", "followup_questions", "followup_turn"},
    "final_chunk": {"text", "followup_questions", "citations"},
}


class _KnowledgeSearchFailed(Exception):
    """Only static, guest-safe messages may cross the VM boundary."""


class _SandboxImageUnavailable(RuntimeError):
    def __init__(self):
        super().__init__("Virtual machine run failed (image)")


def _knowledge_targets(config, user):
    """The server chooses the KB set. The worker cannot expand it."""
    settings = config.get("args") or {}
    kb = config.get("kb_search") or settings.get("kb_search") or {}
    if (not isinstance(kb, dict) or kb.get("enabled") is False or
            any(source.get("use_knowledge_base") is False for source in (config, settings))):
        return []
    ids = kb.get("kb_ids", config.get("kb_ids", settings.get("kb_ids")))
    if not isinstance(ids, list):
        ids = [kb.get("kb_id") or config.get("kb_id") or settings.get("kb_id")]
    targets = list(dict.fromkeys(i.strip() for i in ids if isinstance(i, str) and i.strip()))
    if len(targets) > 30:
        raise ValueError("Too many knowledge bases in a VM run")
    return targets or [f"kb_{user}"]


def _safe_workflow(value):
    if isinstance(value, list):
        return [_safe_workflow(v) for v in value]
    if isinstance(value, dict):
        if any(any(x in str(k).lower() for x in ("password", "api_key", "apikey", "token", "secret", "authorization",
                                                 "mcp_server", "base_url", "config_path")) for k in value):
            raise PermissionError("Workflow contains a private service configuration")
        return {k: _safe_workflow(v) for k, v in value.items()}
    return value


def guest_config(config, user_id=None, *, catalog=None):
    """Never forward raw platform config, provider settings or Tool/MCP parameters."""
    kind = config.get("agent_class")
    if kind not in TYPES:
        raise PermissionError("Unsupported VM agent")
    result = {k: config[k] for k in ("agent_class", "name", "description", "instruction") if isinstance(config.get(k), str)}
    settings = config.get("args") or {}
    result["args"] = {k: settings.get(k, config.get(k)) for k in ("max_iterations", "temperature", "reasoning_enabled")
                      if type(settings.get(k, config.get(k))) in (bool, int, float)}
    raw = config.get("tools")
    if raw is not None and not isinstance(raw, list):
        raise ValueError("Invalid VM tool selection")
    names = [x if isinstance(x, str) else x.get("name") or x.get("tool_name") for x in raw or []
             if isinstance(x, (str, dict))]
    names = [n.strip().removeprefix("tools.") for n in names if isinstance(n, str)]
    all_tools = raw is None or any(n.upper() == "ALL" for n in names)
    workflow_tools = set()
    if kind == "WorkflowAgent":
        from src.agent.workflow.nodes import agent_node_tool_names
        from src.agent.workflow.parser import WorkflowParser

        result["workflow"] = _safe_workflow(config.get("workflow") or settings.get("workflow") or {})
        for node in WorkflowParser.normalize_nodes(result["workflow"]).values():
            node_type = str(node.get("type") or "").strip().lower()
            if node_type in ("tool", "mcp_call"):
                workflow_tools.add(str(node.get("tool") or node.get("tool_name") or "").strip())
            elif node_type in ("agent", "app", "sub_workflow"):
                workflow_tools.update(agent_node_tool_names(node))
    selected = set(names) | {name.removeprefix("tools.") for name in workflow_tools}
    all_tools = all_tools or any(name.upper() == "ALL" for name in workflow_tools)
    result["tools"] = [name for name in TOOLS if all_tools or name in selected]
    catalog = saved_tools(user_id) if catalog is None else catalog
    equipped = [tool for tool in catalog if tool.selected(selected)]
    result["tools"].extend(tool.name for tool in equipped)
    result["skills"] = [name.removeprefix("skills.") for name in sorted(selected)
                        if name.startswith("skills.") and len(name) > len("skills.")]
    deferred = settings.get("deferred_tools", config.get("deferred_tools"))
    if isinstance(deferred, bool):
        result["args"]["deferred_tools"] = deferred
    elif isinstance(deferred, list):
        allowed = set(result["tools"]) | set(result["skills"])
        deferred = [*deferred, *(tool.name for tool in equipped if tool.selected(deferred))]
        result["args"]["deferred_tools"] = list(dict.fromkeys(
            name for name in deferred if isinstance(name, str) and name in allowed))
    return result


def _skill_sources(user_id):
    """Use the authenticated account's directory first, as in SkillsManager."""
    from src.agent.tools.workspace_paths import get_builtin_resource_path, get_workspace_base_path, normalize_user_id

    if user_id is not None:
        if user_id != normalize_user_id(user_id):
            raise PermissionError("Invalid personal skill owner")
        base = get_workspace_base_path()
        if base is not None:
            owner = base / user_id
            root = owner / "skills"
            if any(p.is_symlink() or p.is_junction() for p in (owner, root)):
                raise PermissionError("Personal skill directories cannot be links")
            if root.is_dir():
                # Anchor descriptor walks above the account directory, including
                # both the owner and skills components in the no-follow checks.
                yield base, root
    builtin = get_builtin_resource_path("skills")
    yield builtin, builtin


def _skill_bundles(config, user_id=None):
    """Send bounded copies of explicitly selected skills, never a host mount."""
    from src.agent.sandbox.files import open_file
    from src.agent.tools.skill_tool import SkillTool, normalize_tool_name, strip_emojis

    names = set(config["skills"])
    if not names:
        return {}
    bundles, total = {}, 0
    limit = 512 * 1024
    for anchor, root in _skill_sources(user_id):
        if names <= bundles.keys():
            break
        inherited = set(bundles)
        origins = {}
        manifests = sorted(root.rglob("SKILL.md"), key=lambda entry: entry.parent)
        folders = {entry.parent for entry in manifests}
        for entry in manifests:
            folder = entry.parent
            try:
                with open_file(anchor, entry.relative_to(anchor).as_posix()) as source:
                    data = source.read(limit + 1)
                manifest = data.decode("utf-8-sig")
                metadata, _ = SkillTool.parse_manifest(manifest)
            except (ValueError, OSError):
                continue
            display = strip_emojis(metadata["name"])
            name = normalize_tool_name(display, folder)
            if name in inherited or (name not in names and display not in names):
                continue
            if origins.get(name) in folder.parents:
                continue
            if name in TOOLS or name in {"tool_search", "load_skill", ".", ".."} or name in bundles:
                raise ValueError("Conflicting VM skill names")
            origins[name] = folder
            total += len(data)
            if len(data) > limit or total > _SKILL_TOTAL:
                raise ValueError("VM skill package too large")
            files = {"SKILL.md": manifest}
            for path in sorted(folder.rglob("*")):
                relative = path.relative_to(folder)
                if path == entry or any(p.startswith(".") or p in _SKILL_IGNORED_DIRS for p in relative.parts):
                    continue
                suffix = path.suffix.lower()
                if suffix not in _SKILL_TEXT and suffix not in _SKILL_BINARY:
                    continue
                if len(relative.parts) > 1 and relative.parts[0] not in _SKILL_DIRS:
                    continue
                if path.is_symlink() or path.is_junction() or not path.is_file():
                    continue
                if any(folder / parent in folders for parent in relative.parents if parent.parts):
                    continue  # Nested skills require their own selection.
                with open_file(anchor, path.relative_to(anchor).as_posix()) as source:
                    data = source.read(limit + 1)
                total += len(data)
                if len(files) >= 128 or len(data) > limit or total > _SKILL_TOTAL:
                    raise ValueError("VM skill package too large")
                files[relative.as_posix()] = (
                    {"base64": base64.b64encode(data).decode("ascii")}
                    if suffix in _SKILL_BINARY else data.decode("utf-8-sig"))
            bundles[name] = files
    return bundles


def _history(records):
    roles = {"user_text": "user", "asr_text": "user", "final_result": "assistant"}
    for item in records or []:
        if item.get("type") == "session_context":
            continue
        role = item.get("role") or roles.get(item.get("type"))
        content = item.get("content") or item.get("text")
        if role in ("user", "assistant") and isinstance(content, str):
            yield {"role":role, "content":content}


def _link_staged_citations(citations, files, user):
    from src.agent.sandbox.file_pages import read_page

    linked = []
    for citation in citations:
        metadata = citation.get("metadata")
        if citation.get("type") == "document" and isinstance(metadata, dict):
            path = str(metadata.get("source_path") or "").removeprefix("./")
            path = re.sub(r"^/(?:sessions/[0-9a-f]{64}/work|home/agent/workspace|root/workspace|workspace)/", "", path)
            source = files.attachment_sources.get(path)
            excerpt = str(citation.get("source_highlight") or "")
            line = metadata.get("start_line", 1)
            if source and excerpt and type(line) is int:
                try:
                    original, _ = read_page(files.source / path, line, limit=min(excerpt.count("\n") + 1, 500))
                except (OSError, ValueError):
                    original = ""
            else:
                original = ""
            if source and excerpt and original.strip().startswith(excerpt):
                citation = {key: citation[key] for key in ("id", "index", "content", "source_highlight") if key in citation}
                citation.update(type="session_document", metadata={**source, "start_line": line, "source_excerpt_verified": True})
        linked.append(citation)
    return citation_source_links(linked, user_id=user)


def _model_arguments(payload):
    # Do not accept endpoint, model, headers, provider-specific options, or remote media URLs.
    args = {k: payload[k] for k in ("messages", "tools", "tool_choice", "temperature", "reasoning_enabled")
            if k in payload}
    if payload.get("response_format") == {"type": "json_object"}:
        args["response_format"] = {"type": "json_object"}
    messages = args.get("messages")
    if not isinstance(messages, list) or not messages or len(messages) > 512:
        raise ValueError("Invalid model context")
    for msg in messages:
        if not isinstance(msg, dict) or msg.get("role") not in {"user", "assistant", "tool", "system"}:
            raise ValueError("Invalid model message")
        content = msg.get("content")
        if isinstance(content, list):
            for part in content:
                if part.get("type") == "image_url" and str(part["image_url"]["url"]).startswith("data:image/"):
                    continue
                if part.get("type") != "text" or not isinstance(part.get("text"), str):
                    raise PermissionError("Only inline image or text content is supported")
        elif content is not None and not isinstance(content, str):
            raise ValueError("Invalid message content")
    args["timeout"] = 120
    return args


class RemoteApp:
    agent = listener_thread = None
    run_error = ""
    _background_usage_recorded = False
    personalize = False
    _reply_preferences = None

    def __init__(self, req, agent_config):
        from src.agent.runtime.service import run_service

        authorize(req.user_id)
        self.req = req
        self.agent_name = req.agent_name
        policy = run_service.settings()
        catalog = [tool for tool in saved_tools(req.user_id) if action(tool, policy) != "deny"]
        self.config = guest_config(agent_config, req.user_id, catalog=catalog)
        self.mcp_tools = {tool.name: tool for tool in catalog if tool.name in self.config["tools"]}
        self.config["tools"] = [name for name in self.config["tools"]
                                if name in self.mcp_tools or action(SimpleNamespace(name=name), policy) != "deny"]
        self.kb_ids = _knowledge_targets(agent_config, req.user_id)
        if "kb_search" in self.config["tools"]:
            if not self.kb_ids:
                self.config["tools"].remove("kb_search")
            else:
                self.config["args"]["kb_search"] = {"kb_ids": self.kb_ids}
        self.skills = {name: files for name, files in _skill_bundles(self.config, req.user_id).items()
                       if action(SimpleNamespace(name=name, type="skill"), policy) != "deny"}
        if self.mcp_tools.keys() & self.skills.keys():
            raise ValueError("Conflicting MCP and skill names")
        self.config["tools"].extend(self.skills)
        self.background = (req.agent_args or {}).get("_agent_run_id")
        self.run_id = self.background or "direct-" + uuid.uuid4().hex
        self.closed = threading.Event()
        self.channel = None
        self.model_calls = self.tool_calls = self.kb_calls = 0
        self._tool_receipts = {}
        self._search_visible = False
        self.identity = SimpleNamespace(user_id=req.user_id, name=req.agent_name,
                                        args={"_agent_run_id": self.background})
        self.agent_config = agent_config
        memory = (agent_config.get("memory"), (agent_config.get("args") or {}).get("memory"))
        self._recovery = recovery.TurnRecovery() if (any(v is True for v in memory)
                                                      and all(v is not False for v in memory)) else None
        self._recovery_context = ""

    def _load_recovery(self):
        from src.agent.runtime.service import run_service

        try:
            return recovery.instructions(run_service.store(), self.req.user_id, self.req.agent_name)
        except (OSError, ValueError, sqlite3.Error) as exc:
            _LOG.warning("Unable to read tool recovery memory (%s)", type(exc).__name__)
            return ""

    def _save_recovery(self):
        from src.agent.runtime.service import run_service

        if not self._recovery or not self._recovery.lessons or self.closed.is_set():
            return
        try:
            recovery.remember(run_service.store(), self.req.user_id, self.req.agent_name, self._recovery.lessons)
        except (OSError, ValueError, sqlite3.Error) as exc:
            _LOG.warning("Unable to write tool recovery memory (%s)", type(exc).__name__)

    def _available_tool_names(self, names):
        from src.agent.runtime.service import run_service

        policy = run_service.settings()
        names = set(names).intersection(self.config["tools"])
        available = {name for name in names - self.mcp_tools.keys()
                     if action(SimpleNamespace(name=name), policy) != "deny"}
        if names & self.mcp_tools.keys():
            available.update(tool.name for tool in saved_tools(self.req.user_id)
                             if tool.name in names and tool.name in self.mcp_tools
                             and tool.binding == self.mcp_tools[tool.name].binding
                             and action(tool, policy) != "deny")
        return available

    def close(self):
        self.closed.set()
        if self.channel:
            try:
                self.channel.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def _payload(self, message=None):
        from src.agent.runtime.service import run_service

        req = self.req
        message = req.message if message is None else message
        if not message:
            raise ValueError("VM chat requires a message")
        images = list(message.images or [])
        if message.image:
            images.extend(message.image if isinstance(message.image, list) else [message.image])
        options = {k: v for k, v in req.merged_agent_args().items()
                   if k in {"language", "reasoning_enabled", "enable_reasoning", "thinking_enabled",
                            "enable_thinking", "use_emotion"} and isinstance(v, (str, bool))}
        if evidence := (req.agent_args or {}).get("_route_evidence"):
            options["_route_evidence"] = evidence
        runtime = run_service.settings()
        self._recovery_context = self._load_recovery() if self._recovery else ""
        return {**settings.execution().run_fields(), "user_id": req.user_id, "session_id": req.session_id,
                "run_id": self.run_id, "mcp_tools": [t.manifest() for t in self.mcp_tools.values()],
                "config": self.config, "args": options, "query": message.text or "",
                "images": images, "history": list(_history(req.history)), "skills": self.skills,
                "live_input": getattr(self, "steering", None) is not None,
                **({"tool_recovery": True} if self._recovery else {}),
                "discovery": {"deferred_tools_enabled": runtime.deferred_tools_enabled,
                              "deferred_tools_threshold": runtime.deferred_tools_threshold}}

    def _provider(self):
        from src.agent.base_agent import resolve_model_configs_for_agent, resolve_default_model_name
        from src.agent.providers.llm import get_llm_provider
        actor = self.identity
        if not hasattr(actor, "llm_provider"):
            kind = self.config["agent_class"]
            models = resolve_model_configs_for_agent(actor.name, kind)
            settings = self.agent_config.get("args") or {}
            selected = settings.get("live_model_name" if kind == "LiveAgent" else "llm_model_name")
            actor.model_name = selected if selected in models else resolve_default_model_name(actor.name, models, kind)
            actor.llm_provider = get_llm_provider(actor.model_name, models)
        return actor

    def _model(self, message, emit=None):
        """Produce one call's deltas. TurnStream sends end after all bytes reach the guest."""
        from src.agent.providers.llm.dsml import ToolCallFormatError
        from src.agent.runtime.personalization import preference_scope

        source = getattr(self, "steering", None)
        send = emit or self._send
        if message.get("steering_checkpoint") is True:
            send({"type": "delta", "steering": source.take(force=True) if source else []})
            return
        stream = message.get("stream") is True
        arguments = _model_arguments(message["arguments"])
        if not stream and message["arguments"].get("auxiliary") is True:
            arguments["auxiliary"] = True
        # ToolCatalog adds this read-only helper dynamically. It only searches
        # equipped tools and must undergo the same approval checks as they do.
        self._search_visible = False
        if arguments.get("tools"):
            functions = {item["function"]["name"]: item for item in arguments["tools"]
                         if isinstance(item, dict) and item.get("type") == "function"
                         and isinstance(item.get("function"), dict)
                         and isinstance(item["function"].get("name"), str)}
            available = self._available_tool_names(functions)
            if "tool_search" in functions:
                from src.agent.runtime.service import run_service
                self._search_visible = action(SimpleNamespace(name="tool_search"), run_service.settings()) != "deny"
                if self._search_visible:
                    available.add("tool_search")
            if self.skills:
                available.add("load_skill")
            arguments["tools"] = [item for name, item in functions.items() if name in available] or None
        if arguments.get("tools") and self._recovery_context:
            first, *rest = arguments["messages"]
            if first["role"] == "system" and isinstance(first.get("content"), str):
                arguments["messages"] = [{**first, "content": first["content"] + "\n\n" + self._recovery_context}, *rest]
            else:
                arguments["messages"] = [{"role": "system", "content": self._recovery_context}, *arguments["messages"]]
        def complete(messages):
            self.model_calls += 1
            if self.model_calls > MAX_MODEL_CALLS:
                raise PermissionError("VM model call limit reached")
            with preference_scope(self.req.user_id, self._reply_preferences):
                return usage.metered_completion(self._provider(), stream=stream, **{**arguments, "messages": messages})

        result = (steered_stream(arguments["messages"], source, complete)
                  if stream and source and message.get("steering") is True else complete(arguments["messages"]))
        try:
            for part in result if stream else [result]:
                if self.closed.is_set():
                    return
                if isinstance(part, SteeringUpdate):
                    send({"type": "delta", "steering": part.messages, "previous_answer": part.previous_answer})
                    continue
                data = dataclasses.asdict(part) if dataclasses.is_dataclass(part) else part
                send({"type": "delta", "value": {"choices": data["choices"]}})
        except ToolCallFormatError:
            if not stream or self.closed.is_set():
                raise
            send({"type": "delta", "value": {"choices": [{"finish_reason": "invalid_tool_call"}]}})
        finally:
            if stream and callable(getattr(result, "close", None)):
                result.close()

    def _review(self, name, arguments):
        self.tool_calls += 1
        if self.tool_calls > MAX_TOOL_CALLS:
            raise PermissionError("Tool call limit reached")
        discovery = name == "tool_search" and self._search_visible
        if not isinstance(arguments, dict) or (not discovery and name not in self.config["tools"]):
            raise PermissionError("Unassigned tool")
        mcp = self.mcp_tools.get(name)
        tool = mcp or SimpleNamespace(name=name, type="skill" if name in self.skills else "tool")
        key = canonical_name(tool)
        token = current_run.set((self.req.user_id, self.background) if self.background else None)
        try:
            if mcp:
                approved_connection(self.req.user_id, mcp, include_credentials=False)
            _review_tool(self.identity, tool, arguments, self.closed.is_set)
            if mcp:
                usage.consume(self.req.user_id, "mcp_calls", self.req.agent_name)
            audit.record(self.req.user_id, self.req.user_id, self.run_id, "vm_tool_approved", key)
            return key
        except (PermissionError, RunCapacity):
            audit.record(self.req.user_id, self.req.user_id, self.run_id, "vm_tool_blocked", key)
            raise
        finally:
            current_run.reset(token)

    def _retrieve(self, message) -> bytes:
        """Build the bounded KB reply here. Transport failures must still end the run."""
        from requests.exceptions import Timeout
        from src.common import g_config, logger
        from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient, KnowledgeRetrievalHTTPError

        self.kb_calls += 1
        if self.kb_calls > 30:
            raise PermissionError("Knowledge retrieval limit reached")
        # Target, document filters and identity are fixed by server-side settings.
        user = self.req.user_id
        cfg = self.agent_config
        args = cfg.get("args") or {}
        kb = cfg.get("kb_search") or args.get("kb_search") or {}
        if not self.kb_ids or "kb_search" not in self.config["tools"]:
            raise PermissionError("Knowledge retrieval disabled")
        target = message.get("kb_id") or self.kb_ids[0]
        if target not in self.kb_ids:
            raise PermissionError("Knowledge base not assigned to this Agent")
        query = message.get("query")
        if not isinstance(query, str) or not query.strip():
            raise _KnowledgeSearchFailed("请提供知识库检索内容。")
        query = query[:8000]
        try:
            top_k = max(1, min(10, int(kb.get("top_k") or args.get("top_k") or message.get("top_k", 3))))
        except (ValueError, TypeError, OverflowError):
            raise _KnowledgeSearchFailed("知识库检索条数无效。") from None
        self._review("kb_search", {"query": query, "kb_id": target, "top_k": top_k})
        version = kb.get("doc_version") or cfg.get("doc_version") or args.get("doc_version")
        metadata = {"metadata": {"doc_version": version.strip()}} if isinstance(version, str) and version.strip() else {}
        outcome = "failure"
        try:
            server = g_config.get("knowledge_base", {}).get("server_url", "http://localhost:10706")
            result = KnowledgeBaseClient(server).retrieve(
                user, target, query, kb.get("doc_ids") or cfg.get("doc_ids") or args.get("doc_ids") or [],
                top_k, kb.get("retrieval_type") or args.get("retrieval_type") or "rt_vector",
                kb.get("retrieval_threshold", args.get("retrieval_threshold", 0.1)), **metadata)
            references = result.get("reference_list", [])
            if not isinstance(references, list) or not all(isinstance(item, dict) for item in references):
                raise ValueError("Invalid knowledge base references")
            reply = wire.encode({"type": "reply", "ok": True, "value": {"reference_list": references}})
            outcome = "success"
        except Exception as exc:
            # A failed lookup is a tool result. Keep the agent's channel open
            # without forwarding backend responses or exception details.
            status = exc.status_code if isinstance(exc, KnowledgeRetrievalHTTPError) else None
            if isinstance(exc, (TimeoutError, Timeout)) or status in (408, 504):
                outcome = "timeout"
                raise _KnowledgeSearchFailed("知识库检索超时，本次未获取到参考资料。") from None
            if status in (401, 403, 404):
                if target == f"kb_{user}":
                    raise _KnowledgeSearchFailed("无法访问默认知识库，请在智能体设置中选择可用的知识库。") from None
                raise _KnowledgeSearchFailed("无法访问知识库，请检查智能体选择的知识库及访问权限。") from None
            logger.warning("VM knowledge retrieval failed (%s)", type(exc).__name__)
            raise _KnowledgeSearchFailed("知识库检索失败，本次未获取到参考资料。") from None
        finally:
            audit.record(user, user, self.run_id, audit.TOOL_EVENTS[outcome], "kb_search")
        return reply

    def _tool_status(self, frame):
        receipt, status = frame.get("receipt"), frame.get("status")
        signal = frame.get("recovery")
        if (set(frame) - {"type", "receipt", "status", "recovery"} or not isinstance(receipt, str)
                or not isinstance(status, str) or status not in audit.TOOL_EVENTS):
            raise ValueError("Invalid VM tool status")
        attempt = self._tool_receipts.pop(receipt, None)
        if attempt is None:
            raise ValueError("Unexpected VM tool status")
        name, arguments = attempt
        if "recovery" in frame and (arguments is None or not recovery.valid_signal(signal, status)):
            raise ValueError("Invalid VM tool recovery signal")
        user = self.req.user_id
        audit.record(user, user, self.run_id, audit.TOOL_EVENTS[status], name)
        if self._recovery and arguments is not None:
            self._recovery.observe(name, arguments, status, signal)

    def _send(self, obj):
        self.channel.sendall(wire.encode(obj))

    def _text(self, content):
        return ChunkMessage(chunk_type="final_chunk", data_type="text", content=content,
                            time=now_iso(), agent_name=self.req.agent_name)

    def failure_message(self):
        """Direct chat may already have sent HTTP headers. Return a safe, visible error."""
        req = self.req
        english = (req.agent_args or {}).get("language", "").lower().startswith("en")
        text = ("The VM task did not complete. Check the execution node or retry later." if english else
                "虚拟机任务未完成，请确认执行节点状态或稍后重试。")
        if docker_execution():
            text = ("The Docker task did not complete. Please retry later." if english else
                    "Docker 沙箱任务未完成，请稍后重试。")
        if self.run_error == "Virtual machine model request failed":
            text = "Model request failed. The reply is incomplete." if english else "模型请求失败，回复未完成。"
        elif self.run_error == "Virtual machine stream timed out":
            text = "Sandbox communication timed out. The reply was interrupted." if english else "沙箱通信超时，回复中断。"
        elif self.run_error == "Invalid voice recording":
            text = "Invalid voice recording. Please record again." if english else "录音无法读取，请重新录制。"
        elif self.run_error == "No speech recognized":
            text = "No speech recognized. Please record again." if english else "没有识别到语音，请重新录制。"
        elif self.run_error == "Speech recognition unavailable":
            text = "Speech recognition is unavailable. Please try again later." if english else "语音识别暂不可用，请稍后重试。"
        elif self.run_error == "Speech synthesis unavailable":
            text = "Voice playback is unavailable. Please request a text reply." if english else "语音播报暂不可用，可以改用文字回复。"
        elif self.run_error == "Virtual machine run failed (image)":
            text = "The selected sandbox image is unavailable. Please try again later." if english else "当前沙箱镜像暂不可用，请稍后重试。"
        return AppResponseMessage(user_id=req.user_id, session_id=req.session_id, agent_name=req.agent_name,
                                  chunk_message=self._text("\n\n" + text)).model_dump_json() + "\n"

    def _stream(self, reader, files):
        with closing(TurnStream(self.channel, reader, self.closed)) as frames:
            yield from self._process_frames(frames, files)

    def _process_frames(self, frames, files):
        request = self.req
        inputs = done = False
        recheck_at = 0.0
        buffered = None
        for frame in frames:
            op = frame.get("type")
            if self.closed.is_set():
                return
            if buffered is not None and op != "chunk":
                yield buffered
                buffered = None
            # Always authorize privileged requests. Avoid a storage read for every display token.
            if op not in ("chunk", "tick") or time.monotonic() >= recheck_at:
                authorize(request.user_id)
                recheck_at = time.monotonic() + 1
            if op == "tick":
                continue
            if op == "error":
                reason = frame.get("code")
                if reason == "stream_timeout":
                    raise TimeoutError("VM controller stream timed out")
                if reason == "image" and not inputs:
                    raise _SandboxImageUnavailable()
                if reason not in ("queue_full", "timeout", "cancelled", "conflict", "worker_failed",
                                  "capacity", "resources", "runtime", "storage", "image"):
                    reason = "unavailable"
                raise RuntimeError(f"Virtual machine run failed ({reason})")
            if op == "released" and done:
                artifacts = files.commit()
                self._save_recovery()
                if artifacts:
                    links = []
                    for item in artifacts:
                        title = re.sub(r"([\\\[\]])", r"\\\1", item["filename"])
                        links.append(f"- [{title}]({item['download_url']})")
                    yield self._text("\n\n" + "\n".join(links))
                return
            if done:
                raise ValueError("Unexpected VM result after completion")
            if op == "inputs" and not inputs:
                for item in files.inputs():
                    self._send({"type": "reply", "value": item})
                self._send({"type": "end"})
                inputs = True
            elif not inputs:
                raise ValueError("VM failed to initialize")
            elif op == "model":
                self.listener_thread = frames.start(self._model, frame)
            elif op in ("review", "kb"):
                try:
                    if op == "review":
                        name = self._review(frame["name"], frame["arguments"])
                        value = uuid.uuid4().hex
                        if mcp := self.mcp_tools.get(frame["name"]):
                            connection = approved_connection(self.req.user_id, mcp)
                            self._tool_receipts[value] = (name, None)
                            value = {"receipt": value, "connection": connection}
                        else:
                            name = name or frame["name"]
                            arguments = frame["arguments"] if self._recovery and name in recovery.PROCESS_TOOLS else None
                            self._tool_receipts[value] = (name, arguments)
                            if name == "tool_search" and frame.get("catalog") is True:
                                value = {"receipt": value, "available": sorted(
                                    self._available_tool_names(self.config["tools"]))}
                        reply = wire.encode({"type": "reply", "ok": True, "value": value})
                    else:
                        reply = self._retrieve(frame)
                except _KnowledgeSearchFailed as exc:
                    self._send({"type": "reply", "ok": False, "message": f"kb_search 工具执行失败。{exc}"})
                except PermissionError:
                    self._send({"type": "reply", "ok": False, "message": "Tool was not authorized"})
                except RunCapacity:
                    self._send({"type": "reply", "ok": False, "message": "Daily MCP call quota reached"})
                else:
                    self.channel.sendall(reply)
            elif op == "tool_status":
                self._tool_status(frame)
            elif op == "artifact":
                files.receive(frame)
            elif op == "chunk":
                chunk = ChunkMessage.model_validate(frame["value"])
                if chunk.data_type not in DISPLAY_TYPES.get(chunk.chunk_type, set()):
                    raise ValueError("Unexpected VM display event")
                if chunk.data_type in ("text", "reasoning_content") and not isinstance(chunk.content, str):
                    raise ValueError("Expected text output from the VM")
                if chunk.data_type == "followup_turn":
                    if not getattr(self, "steering", None):
                        raise ValueError("Unexpected live input acknowledgement")
                    chunk.content = self.steering.deliver(chunk.content)
                chunk.agent_name = request.agent_name
                # Background delivery commits each event to SQLite. Combine
                # adjacent tokens already in this read, never wait for more.
                if buffered is not None:
                    if (buffered.chunk_type, buffered.data_type, buffered.emotion) == (
                            chunk.chunk_type, chunk.data_type, chunk.emotion):
                        chunk.content = buffered.content + chunk.content
                    else:
                        yield buffered
                    buffered = None
                if (self.background and frames.more_buffered and chunk.data_type in ("reasoning_content", "text")
                        and len(chunk.content) < 4096):
                    buffered = chunk
                else:
                    yield chunk
            elif op == "done":
                done = True
            else:
                raise ValueError("Unknown VM operation")

    def _sandbox_chunks(self, payload, files, info):
        recorded = False
        for attempt in range(2):
            try:
                with wire.connect() as channel, channel.makefile("rb") as reader:
                    self.channel = channel
                    if self.closed.is_set():
                        return
                    authorize(self.req.user_id)
                    if not recorded:
                        if not self.background:
                            usage.record_agent_invocation(self.identity, user_turn=True)
                        attachments = getattr(self, "input_attachments", None)
                        append_session_message(**info, role="user", content=payload["query"],
                                               source="vm", record_type="user_text",
                                               extra={"attachments": attachments} if attachments else None)
                        recorded = True
                    channel.sendall(wire.encode({**payload, "artifact_limit": files.limit}))
                    yield from self._stream(reader, files)
                return
            except _SandboxImageUnavailable:
                archive_id = payload.get("archive_id")
                if attempt or not archive_id or not docker_execution():
                    raise
            finally:
                self.channel = None

            # Changing the worker image invalidates the controller's prepared
            # image. Recover from the approved archive only before a turn starts.
            with _IMAGE_PREPARATION:
                if self.closed.is_set():
                    return
                authorize(self.req.user_id)
                try:
                    if settings.execution().archive_id != archive_id:
                        raise _SandboxImageUnavailable()
                    wire.prepare_stored_image(archive_id)
                except (RuntimeError, ValueError, OSError, EOFError) as exc:
                    raise _SandboxImageUnavailable() from exc

    def run(self):
        from .transfer import PlatformFiles
        req = self.req
        if self.closed.is_set():
            return
        message = req.message
        speech = None
        voice_reply = req.response_type in ("audio", "mixed")
        if (message and message.audio) or voice_reply:
            from src.apps.turn_speech import TurnSpeech
            speech = TurnSpeech(self.closed, req.merged_agent_args().get("language"))
        info = dict(user_id=req.user_id, session_id=req.session_id, agent_name=req.agent_name)
        if message and message.audio:
            if not (message.text or "").strip():
                try:
                    transcript = speech.transcribe(message.audio)
                except RuntimeError as exc:
                    if self.closed.is_set():
                        return
                    self.run_error = str(exc)
                    raise
                if self.closed.is_set():
                    return
                message = message.model_copy(update={"text": transcript})
                chunk = self._text(transcript).model_copy(update={"agent_name": "asr"})
                yield AppResponseMessage(**{**info, "agent_name": "asr"}, chunk_message=chunk).model_dump_json() + "\n"
            message = message.model_copy(update={"audio": None})
        if self.closed.is_set():
            return
        if self.personalize:
            from src.agent.runtime.personalization import turn_preferences

            self._reply_preferences = turn_preferences(req.user_id, message.text if message else "",
                                                       req.merged_agent_args().get("language"),
                                                       session_id=req.session_id)
        payload = self._payload(message)
        answer, reasoning = [], []
        citations = []
        citation_status = None
        reply_emotion = None
        # Persist positions in Unicode code points so history can interleave
        # display events with the single assistant message used for context.
        reply_offset = 0
        pending_reasoning = []
        pending_size = 0
        last_write = 0.0

        def save_reasoning():
            nonlocal pending_size, last_write
            if not pending_reasoning:
                return
            append_session_event(**info, event_type="chunk", content="".join(pending_reasoning),
                                 chunk_type="intermediate_chunk", data_type="reasoning_content",
                                 extra={"reply_offset": reply_offset})
            pending_reasoning.clear()
            pending_size = 0
            last_write = time.monotonic()

        def save_answer():
            save_reasoning()
            if answer:
                text = "".join(answer)
                used = annotate_used_citations(text, citations)
                append_session_message(**info, role="assistant", content=text,
                                       reasoning_content="".join(reasoning), source="vm", record_type="final_result",
                                       extra={**({"citations": used} if used else {}),
                                              **({"citation_status": citation_status} if citation_status else {})})

        day = usage.consume(req.user_id, "sandbox_jobs", req.agent_name)
        started = time.monotonic()
        try:
            with (
                PlatformFiles(req.user_id, req.session_id, self.run_id) as files,
                closing(self._sandbox_chunks(payload, files, info)) as chunks,
            ):
                for chunk in chunks:
                    # Live delivery stays immediate. Avoid reading and rewriting
                    # the entire history file for every reasoning token.
                    if chunk.data_type == "followup_turn":
                        save_answer()
                        answer.clear()
                        reasoning.clear()
                        citations.clear()
                        citation_status = None
                        reply_emotion = None
                        reply_offset = 0
                        append_session_message(**info, role="user", content=chunk.content,
                                               source="live_input", record_type="user_text")
                    elif chunk.chunk_type == "intermediate_chunk" and chunk.data_type == "reasoning_content":
                        text = str(chunk.content)
                        reasoning.append(text)
                        pending_reasoning.append(text)
                        pending_size += len(text)
                        if pending_size >= 4096 or time.monotonic() - last_write >= 0.25:
                            save_reasoning()
                    else:
                        save_reasoning()
                        if chunk.chunk_type == "final_chunk" and chunk.data_type == "text":
                            answer.append(chunk.content)
                            reply_emotion = chunk.emotion or reply_emotion
                            reply_offset += len(chunk.content)
                        elif chunk.data_type == "citations":
                            try:
                                value = json.loads(chunk.content) if isinstance(chunk.content, str) else chunk.content
                            except ValueError:
                                continue
                            incoming = value.get("citations") if isinstance(value, dict) else value
                            status = value.get("citation_status") if isinstance(value, dict) else None
                            citations[:] = _link_staged_citations(merge_citations(
                                citations, incoming if isinstance(incoming, list) else [],
                            ), files, req.user_id)
                            citation_status = status if isinstance(status, dict) and not citations else None
                            chunk.content = json.dumps(
                                {"citations": citations, "citation_status": citation_status} if isinstance(value, dict) else citations,
                                ensure_ascii=False,
                            )
                        elif chunk.chunk_type == "intermediate_chunk":
                            append_session_event(**info, event_type="chunk", content=chunk.content,
                                                 chunk_type=chunk.chunk_type, data_type=chunk.data_type,
                                                 extra={"reply_offset": reply_offset})
                    if req.response_type != "audio" or chunk.data_type == "followup_turn":
                        yield AppResponseMessage(**info, chunk_message=chunk).model_dump_json() + "\n"
        except Exception as exc:
            if not self.closed.is_set():
                # No remote logs, provider exceptions or credentials in chat events.
                if isinstance(exc, (ModelRequestFailed, TimeoutError)):
                    self.run_error = ("Virtual machine stream timed out" if isinstance(exc, TimeoutError)
                                      else "Virtual machine model request failed")
                    raise RuntimeError(self.run_error) from exc
                if isinstance(exc, _SandboxImageUnavailable):
                    self.run_error = str(exc)
                if isinstance(exc, RuntimeError) and str(exc).startswith("Virtual machine"):
                    raise
                raise RuntimeError("Virtual machine task failed or lost contact with its execution node") from exc
        finally:
            usage.record(req.user_id, day, req.agent_name, "", {"sandbox_ms": int((time.monotonic()-started)*1000)})
            save_answer()
        if voice_reply and answer and not self.closed.is_set():
            spoken = False
            with closing(speech.speak("".join(answer), reply_emotion)) as audio_stream:
                for audio in audio_stream:
                    if self.closed.is_set():
                        return
                    spoken = True
                    chunk = ChunkMessage(chunk_type="final_chunk", data_type="audio", time=now_iso(),
                                         agent_name=req.agent_name, content=base64.b64encode(audio).decode("ascii"))
                    yield AppResponseMessage(**info, chunk_message=chunk).model_dump_json() + "\n"
            if not spoken and not self.closed.is_set():
                if req.response_type == "audio":
                    self.run_error = "Speech synthesis unavailable"
                    raise RuntimeError(self.run_error)
                chunk = ChunkMessage(chunk_type="final_chunk", data_type="event", time=now_iso(),
                                     agent_name=req.agent_name, content="VOICE_REPLY_UNAVAILABLE")
                yield AppResponseMessage(**info, chunk_message=chunk).model_dump_json() + "\n"
