import asyncio
import json
import uuid
from collections import OrderedDict
from pathlib import Path
from threading import Lock
from time import monotonic
from typing import Annotated, Any, Dict, List, Literal, Optional
from fastapi import File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.api.settings_security import preserve_secrets, redact_config
from src.common.constants import *
from src.common import logger
from src.agent.tools.tools_manager import ToolsManager
from src.agent.tools.skills_manager import SkillsManager
from src.agent.tools.workspace_paths import get_builtin_resource_path, get_user_skills_path
from src.agent.agents_manager import AgentsManager
from src.agent import vm
from src.agent.vm.routing import ToolStatus, chat_tool_status, is_local_qa
from src.agent.base_agent import _coerce_optional_bool, _REASONING_ARG_KEYS
from src.agent.tools.workflow_design_tool import normalize_workflow_design_payload, validate_workflow_agent_config

#************************************************agents admin api************************************************
class ChatAvailability(BaseModel):
    tool_status: ToolStatus
    qa_agents: list[str]


class GetAgentsResponse(BaseResponse):
    agents: Dict
    chat_availability: ChatAvailability | None = None

class CreateAgentsRequest(BaseRequest):
    agent_name: str
    agent_config: Dict

class DeleteAgentsRequest(BaseRequest):
    agent_name: str

class GenerateWorkflowRequest(BaseRequest):
    mode: str = "create"
    description: str
    current_agent_config: Dict[str, Any] = {}

class GenerateWorkflowResponse(BaseResponse):
    agent_config: Dict[str, Any]
    validation: Dict[str, Any]
    summary: str = ""
    raw_output: str = ""

class AgentSettingsResponse(BaseResponse):
    agent_name: str
    settings: Dict[str, Any]
    agent_config: Dict[str, Any]

class UpdateAgentSettingsRequest(BaseRequest):
    agent_name: str
    settings: Dict[str, Any]


#************************************************mcp admin api************************************************
class GetMcpsResponse(BaseResponse):
    mcp_configs: Dict
    managed_connections: List[Dict[str, Any]]

class GetToolsResponse(BaseResponse):
    mcp_selectable: bool = False
    mcp_issues: Dict[str, str] = {}
    mcp_disabled: bool = False
    tools: List[Dict[str, Any]]

class UpdateMcpConfigsRequest(BaseRequest):
    mcp_configs: Dict[str, Any]
    refresh_only: bool = False
    service_name: str | None = None
    clear_fields: list[Literal["args", "env", "headers"]] = []

class DeleteMcpsRequest(BaseRequest):
    mcp_name: str

#************************************************skills api************************************************
class GetSkillsResponse(BaseResponse):
    skills: List[str]
    skill_details: Dict[str, Any] = {}

class DeleteSkillsRequest(BaseRequest):
    skill_dir: str

class UploadSkillsRequest(BaseRequest):
    pass

class UploadSkillsResponse(BaseResponse):
    uploaded_skills: List[str] = []
    upload_details: Dict[str, Any] = {}


AGENT_SETTING_FIELDS = {"max_iterations", "max_iteration", "temperature", "max_conversation_docs", "reasoning_enabled"}


def _agent_default_max_iterations(agent_config: Dict[str, Any]) -> int:
    return 15 if str(agent_config.get("agent_class") or "") == "LoopAgent" else 10


def _coerce_optional_int_setting(
    settings: Dict[str, Any],
    key: str,
    *,
    min_value: int,
    max_value: int,
) -> Optional[int]:
    value = settings.get(key)
    if value is None:
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{key} must be an integer") from exc
    if parsed < min_value or parsed > max_value:
        raise ValueError(f"{key} must be between {min_value} and {max_value}")
    return parsed


def _coerce_optional_float_setting(
    settings: Dict[str, Any],
    key: str,
    *,
    min_value: float,
    max_value: float,
) -> Optional[float]:
    value = settings.get(key)
    if value is None:
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{key} must be a number") from exc
    if parsed < min_value or parsed > max_value:
        raise ValueError(f"{key} must be between {min_value} and {max_value}")
    return parsed


def _resolved_agent_settings(agent_config: Dict[str, Any]) -> Dict[str, Any]:
    agent_class = str(agent_config.get("agent_class") or "")
    raw_temperature = agent_config.get("temperature")
    raw_max_docs = agent_config.get("max_conversation_docs")
    reasoning = agent_class in {"LoopAgent", "TaskAgent"}
    for key in _REASONING_ARG_KEYS:
        parsed = _coerce_optional_bool(agent_config.get(key))
        if parsed is not None:
            reasoning = parsed
            break
    settings = {
        "reasoning_enabled": reasoning,
        "temperature": float(raw_temperature) if raw_temperature is not None else None,
        "max_conversation_docs": int(raw_max_docs) if raw_max_docs is not None else 10,
    }
    if agent_class == "LoopAgent":
        raw_max_iterations = agent_config.get("max_iterations", agent_config.get("max_iteration"))
        settings["max_iterations"] = int(raw_max_iterations) if raw_max_iterations is not None else _agent_default_max_iterations(agent_config)
    return settings


def _normalize_agent_settings_patch(settings: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(settings, dict):
        raise ValueError("settings must be an object")
    unknown_fields = sorted(set(settings) - AGENT_SETTING_FIELDS)
    if unknown_fields:
        raise ValueError(f"unsupported agent setting(s): {', '.join(unknown_fields)}")

    patch: Dict[str, Any] = {}
    if "reasoning_enabled" in settings:
        value = settings["reasoning_enabled"]
        parsed = _coerce_optional_bool(value)
        if value is not None and parsed is None:
            raise ValueError("reasoning_enabled must be a boolean")
        patch["reasoning_enabled"] = parsed
    max_key = "max_iterations" if "max_iterations" in settings else "max_iteration" if "max_iteration" in settings else ""
    if max_key:
        patch["max_iterations"] = _coerce_optional_int_setting(settings, max_key, min_value=1, max_value=100)
    if "temperature" in settings:
        patch["temperature"] = _coerce_optional_float_setting(settings, "temperature", min_value=0.0, max_value=2.0)
    if "max_conversation_docs" in settings:
        patch["max_conversation_docs"] = _coerce_optional_int_setting(
            settings,
            "max_conversation_docs",
            min_value=0,
            max_value=50,
        )
    return patch


def _apply_agent_settings_patch(agent_config: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]:
    next_config = dict(agent_config)
    agent_class = str(next_config.get("agent_class") or "")
    next_config.pop("max_iteration", None)
    for key, value in patch.items():
        if key == "max_iterations" and agent_class != "LoopAgent":
            next_config.pop("max_iterations", None)
            continue
        if value is None:
            next_config.pop(key, None)
        else:
            next_config[key] = value
    return next_config


def _extract_json_object(text: str) -> Dict[str, Any]:
    stripped = str(text or "").strip()
    if not stripped:
        raise ValueError("workflow designer returned an empty response")
    try:
        parsed = json.loads(stripped)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("workflow designer did not return a JSON object")
    candidate = stripped[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        return json.loads(_escape_json_string_control_chars(candidate))


def _escape_json_string_control_chars(text: str) -> str:
    result: List[str] = []
    in_string = False
    escaped = False
    for char in text:
        if escaped:
            result.append(char)
            escaped = False
            continue
        if char == "\\":
            result.append(char)
            escaped = True
            continue
        if char == '"':
            result.append(char)
            in_string = not in_string
            continue
        if in_string and char == "\n":
            result.append("\\n")
            continue
        if in_string and char == "\r":
            result.append("\\r")
            continue
        if in_string and char == "\t":
            result.append("\\t")
            continue
        result.append(char)
    return "".join(result)


def _workflow_designer_query(req: GenerateWorkflowRequest) -> str:
    payload = {
        "mode": "edit" if str(req.mode or "").strip().lower() == "edit" else "create",
        "description": req.description,
        "current_agent_config": req.current_agent_config or {},
        "requirements": [
            "Return a complete WorkflowAgent config.",
            "Use workflow_resource_catalog before selecting tools, skills, or knowledge bases.",
            "Use workflow_submit_design for the final answer.",
            "Do not save the workflow. The UI will apply the result to the editor first.",
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


#************************************************agents admin api************************************************
async def get_agents_api(user_id: str):
    # 实现获取Agents的逻辑
    try:
        manager = AgentsManager(user_id=user_id)
        configs = manager.load_all_agents_configs()
        from src.agent.catalog import Catalog, agent_prompt_reference

        for name, config in configs.items():
            if agent_prompt_reference(config):
                try:
                    configs[name] = Catalog().inline_prompt(user_id, config)
                except ValueError:
                    # Keep the editor available when an old imported reference is missing.
                    continue
        availability = None
        if vm.required(user_id):
            # Keep deployment details and the list of authorized accounts private.
            qa_agents = [
                name for name, config in configs.items()
                if not (config.get("internal") or config.get("hidden_from_chat"))
                and is_local_qa(config, AgentsManager._agentsDict.get(str(config.get("agent_class"))))
            ]
            availability = ChatAvailability(tool_status=await asyncio.to_thread(chat_tool_status, user_id), qa_agents=qa_agents)
        return GetAgentsResponse(agents=redact_config(configs), chat_availability=availability,
                                 result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
                                 result_message="Success")
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED, f"Failed to get agents: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def create_agents_api(req: Annotated[CreateAgentsRequest, "CreateAgentsRequest description"]):
    # 实现创建Agents的逻辑
    try:
        manager = AgentsManager(user_id=req.user_id)
        existing = manager.load_agent_config(req.agent_name) or {}
        manager.save_agent(preserve_secrets(req.agent_config, existing), req.agent_name)
        # Add logic to create agent using editor and req.agent_name, req.agent_config
        return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Agent created successfully")
    except PermissionError as e:
        raise HTTPException(403, str(e)) from e
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_CREATE_FAILED, f"Failed to create agent: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def update_agents_api(req: Annotated[CreateAgentsRequest, "CreateAgentsRequest description"]):
    # 实现更新Agents的逻辑
    try:
        manager = AgentsManager(user_id=req.user_id)
        existing = manager.load_agent_config(req.agent_name) or {}
        manager.save_agent(preserve_secrets(req.agent_config, existing), req.agent_name)
        # Add logic to create agent using editor and req.agent_name, req.agent_config
        return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Agent updated successfully")
    except PermissionError as e:
        raise HTTPException(403, str(e)) from e
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, f"Failed to update agent: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
async def delete_agents_api(req: Annotated[DeleteAgentsRequest, "DeleteAgentsRequest description"]):
    # 实现删除Agents的逻辑
    try:
        manager = AgentsManager(user_id=req.user_id)
        success = manager.delete_agent(req.agent_name)
        if success:
            return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Agent deleted successfully")
        else:
            raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_DELETE_FAILED, f"Agent {req.agent_name} not found")
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_DELETE_FAILED, f"Failed to delete agent: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


async def generate_workflow_api(req: Annotated[GenerateWorkflowRequest, "GenerateWorkflowRequest description"]):
    if vm.required():
        raise HTTPException(403, "The workflow designer requires VM execution and is unavailable on the API host")
    try:
        description = str(req.description or "").strip()
        if not description:
            raise ValueError("description is required")

        manager = AgentsManager(user_id=req.user_id)
        designer_config = manager.load_agent_config("workflow_designer_agent")
        if designer_config is None:
            raise ValueError("workflow_designer_agent is not configured")

        designer = AgentsManager.create_agent(
            designer_config,
            user_id=req.user_id,
            session_id=f"workflow_designer_{uuid.uuid4().hex}",
            args={
                "suppress_tool_iteration_text": True,
                "stop_after_tool_call_names": ["workflow_submit_design"],
                "reasoning_enabled": False,
                "llm_timeout": 60,
            },
        )
        query = _workflow_designer_query(req)

        def collect_designer_output() -> str:
            raw_parts: List[str] = []
            for chunk in designer.generate(query, history=[]):
                if getattr(chunk, "chunk_type", "") == "final_chunk" and getattr(chunk, "data_type", "") == "text":
                    raw_parts.append(str(getattr(chunk, "content", "") or ""))
            return "".join(raw_parts).strip()

        raw_output = await asyncio.to_thread(collect_designer_output)
        parsed = _extract_json_object(raw_output)
        agent_config = parsed.get("agent_config") if isinstance(parsed.get("agent_config"), dict) else parsed
        normalized = normalize_workflow_design_payload(agent_config=agent_config)
        validation = validate_workflow_agent_config(normalized["agent_config"], user_id=req.user_id)
        if not validation.get("valid"):
            raise ValueError("; ".join(validation.get("errors") or ["workflow design validation failed"]))
        return GenerateWorkflowResponse(
            agent_config=normalized["agent_config"],
            validation=validation,
            summary=str(parsed.get("summary") or normalized.get("summary") or ""),
            raw_output=raw_output,
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Workflow generated successfully",
        )
    except ValueError as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, str(e), status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, f"Failed to generate workflow: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


async def get_agent_settings_api(user_id: str, agent_name: str):
    try:
        manager = AgentsManager(user_id=user_id)
        agent_config = manager.load_agent_config(agent_name)
        if agent_config is None:
            raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_NOT_CONFIGURED, f"Agent {agent_name} not found", status_code=status.HTTP_404_NOT_FOUND)
        return AgentSettingsResponse(
            agent_name=str(agent_config.get("name") or agent_name),
            settings=_resolved_agent_settings(agent_config),
            agent_config=redact_config(agent_config),
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Success",
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED, f"Failed to get agent settings: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


async def update_agent_settings_api(req: Annotated[UpdateAgentSettingsRequest, "UpdateAgentSettingsRequest description"]):
    try:
        manager = AgentsManager(user_id=req.user_id)
        agent_config = manager.load_agent_config(req.agent_name)
        if agent_config is None:
            raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_NOT_CONFIGURED, f"Agent {req.agent_name} not found", status_code=status.HTTP_404_NOT_FOUND)
        patch = _normalize_agent_settings_patch(req.settings or {})
        next_config = _apply_agent_settings_patch(agent_config, patch)
        manager.save_agent(next_config, req.agent_name, _replace=True)
        saved_config = manager.load_agent_config(str(next_config.get("name") or req.agent_name)) or next_config
        return AgentSettingsResponse(
            agent_name=str(saved_config.get("name") or req.agent_name),
            settings=_resolved_agent_settings(saved_config),
            agent_config=redact_config(saved_config),
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Agent settings updated successfully",
        )
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, str(e), status_code=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, f"Failed to update agent settings: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)



#************************************************mcp admin api************************************************
async def get_mcps_api(user_id: str):
    # 实现获取Mcps的逻辑
    try:
        from src.agent.vm.mcp_demo import demo_connections, matches_example
        from src.agent.tools.mcps_manager import read_account_mcp_config

        mcp_configs = await asyncio.to_thread(read_account_mcp_config, user_id)
        servers = mcp_configs.get("mcp_servers") or {}
        connections = [
            {**example, "matches_saved_config": matches_example(example, servers.get(example["name"]))}
            for example in demo_connections()
        ]
        return GetMcpsResponse(mcp_configs=redact_config(mcp_configs), managed_connections=connections,
                               result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Success")
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED, f"Failed to get mcps: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def get_tools_api(user_id: str):
    try:
        virtual = vm.required(user_id)
        if virtual:
            try:
                vm.authorize(user_id)
            except PermissionError:
                return GetToolsResponse(tools=[], mcp_disabled=True, result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
                                        result_message="Tool execution is disabled for this account")
            from src.agent.vm.tool_catalog import tools as guest_tools
            loaded_tools = guest_tools(Path.cwd())
        else:
            manager = ToolsManager.get_instance(user_id=user_id)
            loaded_tools = list(getattr(manager, "tools", []) or []) + list(getattr(manager, "function_tools", []) or [])
        from src.agent.vm.mcp_catalog import saved_tools
        issues = {}
        if virtual:
            loaded_tools.extend(await asyncio.to_thread(saved_tools, user_id, issues=issues))
        else:
            loaded_tools.extend(getattr(manager, "mcp_tools", []))
            issues = dict(getattr(getattr(manager, "mcps_manager", None), "discovery_issues", {}))
        tools: List[Dict[str, Any]] = []
        for tool in loaded_tools:
            name = str(getattr(tool, "name", "") or "").strip()
            if not name:
                continue
            try:
                parameters = tool.parameters
            except Exception:
                parameters = {"type": "object", "properties": {}}
            if not isinstance(parameters, dict):
                parameters = {"type": "object", "properties": {}}
            tools.append(
                {
                    "name": name,
                    "display_name": str(getattr(tool, "display_name", "") or name),
                    "description": str(getattr(tool, "description", "") or ""),
                    "parameters": parameters,
                    **({"mcp_transport": tool.transport, "mcp_service": tool.mcp_server_name,
                        "mcp_tool": tool.remote_name, "legacy_name": tool.legacy_name}
                       if getattr(tool, "mcp_server_name", None) else {}),
                }
            )
        tools.sort(key=lambda item: str(item.get("display_name") or item.get("name") or ""))
        return GetToolsResponse(tools=tools, mcp_selectable=not virtual, mcp_issues=issues,
                                result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Success")
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED, f"Failed to get tools: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def update_mcp_configs_api(req: Annotated[UpdateMcpConfigsRequest, "UpdateMcpConfigsRequest description"]):
    # 实现更新Mcps的逻辑
    try:
        from src.agent.tools.mcp_oauth import profiles

        incoming = req.mcp_configs.get("mcp_servers") or {}
        if not isinstance(incoming, dict):
            raise HTTPException(422, "Invalid MCP configuration")
        if incoming.keys() & profiles().keys():
            raise ValueError("OAuth connection names are reserved by deployment configuration")
        manager = ToolsManager.get_instance(user_id=req.user_id)
        changed = None
        if not req.refresh_only:
            current = manager.load_mcp_configs()
            previous = current.get("mcp_servers") or {}
            from src.agent.vm.mcp_runtime import tls_verification, transport
            name = req.service_name
            if name is not None:
                if incoming.keys() != {name} or not isinstance(incoming[name], dict):
                    raise HTTPException(422, "Invalid MCP service edit")
                if name not in previous:
                    raise HTTPException(404, "MCP service no longer exists")
                existing = previous[name]
                patch = incoming[name]
                config = preserve_secrets({**existing, **patch}, existing)
                for field in ("env", "headers"):
                    if patch.get(field):
                        config[field] = patch[field]
                if transport(config) == "stdio":
                    obsolete = ("url", "headers", "ssl_verify", "ca_cert")
                else:
                    obsolete = ("command", "args", "env")
                for field in (*obsolete, *req.clear_fields):
                    config.pop(field, None)
                servers = {**previous, name: config}
                saved = {**current, "mcp_servers": servers}
                edited = [config]
                changed = {name}
            else:
                saved = preserve_secrets(req.mcp_configs, current)
                servers = saved.get("mcp_servers") or {}
                edited = servers.values()
            for config in edited:
                if not isinstance(config, dict):
                    raise HTTPException(422, "Invalid MCP configuration")
                # Redacted certificate placeholders retain the saved PEM only in custom mode.
                if config.get("ssl_verify") != "custom":
                    config.pop("ca_cert", None)
                try:
                    tls_verification(config)
                except ValueError:
                    raise HTTPException(422, "Invalid MCP TLS settings or certificate") from None
            if name is None and previous != servers:
                changed = {key for key, value in servers.items() if previous.get(key) != value}
            manager.update_mcp_config(saved)
        if vm.required(req.user_id):
            from src.agent.vm.mcp_catalog import refresh
            try:
                await asyncio.to_thread(refresh, req.user_id, changed)
            except (PermissionError, OSError, EOFError, RuntimeError, ValueError):
                return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
                                    result_message="MCP discovery unavailable")
        elif req.refresh_only:
            manager.mcps_manager.reload()
            manager.mcp_tools = list(manager.mcps_manager.get_tools())
        return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Mcp updated successfully")
    except HTTPException:
        raise
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED, f"Failed to update mcp: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

#************************************************functions api************************************************
#************************************************skills api************************************************
_SKILL_CATALOG_TTL = 15.0
_SKILL_CATALOG_CACHE_LIMIT = 16
_skill_catalog_cache: OrderedDict[
    tuple[str, Optional[Path], Path], tuple[float, Dict[str, Dict[str, Any]]]
] = OrderedDict()
_skill_catalog_lock = Lock()
_skill_catalog_revision = 0


def _invalidate_skill_catalog(user_id: str) -> None:
    global _skill_catalog_revision
    with _skill_catalog_lock:
        # An in-flight list must not publish a snapshot taken before this write.
        _skill_catalog_revision += 1
        for key in tuple(_skill_catalog_cache):
            if key[0] == user_id:
                del _skill_catalog_cache[key]


def _read_skill_catalog(user_id: str, *, refresh: bool = False) -> Dict[str, Dict[str, Any]]:
    key = (user_id, get_user_skills_path(user_id), get_builtin_resource_path("skills"))
    with _skill_catalog_lock:
        saved = _skill_catalog_cache.get(key)
        if not refresh and saved and saved[0] > monotonic():
            _skill_catalog_cache.move_to_end(key)
            return saved[1]
        _skill_catalog_cache.pop(key, None)
        revision = _skill_catalog_revision

    details = SkillsManager(user_id=user_id, catalog_only=True).get_skills_details()
    manifest_length = sum(len(detail["skill_md"]) for detail in details.values())
    with _skill_catalog_lock:
        if revision == _skill_catalog_revision and manifest_length <= 1024 * 1024:
            _skill_catalog_cache[key] = (monotonic() + _SKILL_CATALOG_TTL, details)
            _skill_catalog_cache.move_to_end(key)
            if len(_skill_catalog_cache) > _SKILL_CATALOG_CACHE_LIMIT:
                _skill_catalog_cache.popitem(last=False)
    return details


async def get_skills_api(user_id: str, refresh: bool = False):
    try:
        skill_details = await asyncio.to_thread(_read_skill_catalog, user_id, refresh=refresh)
        return GetSkillsResponse(skills=list(skill_details), skill_details=skill_details, result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Success")
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED, f"Failed to get skills: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def delete_skills_api(req: Annotated[DeleteSkillsRequest, "DeleteSkillsRequest description"]):
    try:
        manager = ToolsManager.get_instance(user_id=req.user_id)
        deleted = manager.delete_skill(req.skill_dir)
        if deleted:
            _invalidate_skill_catalog(req.user_id)
            return BaseResponse(result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS, result_message="Skill deleted successfully")
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_DELETE_FAILED, f"Skill {req.skill_dir} not found")
    except HTTPException:
        raise
    except PermissionError as e:
        raise HTTPException(403, str(e)) from e
    except Exception as e:
        raise_http_exception(AgentOperatorResultCode.AGENT_RESULT_CODE_DELETE_FAILED, f"Failed to delete skill: {e}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def upload_skills_api(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...)):
    try:
        from src.api.security import bind_user_id, current_user

        req = UploadSkillsRequest.model_validate_json(data)
        actor = current_user()
        owner = bind_user_id(req.user_id, self_only=True) if actor else req.user_id
        manager = ToolsManager.get_instance(user_id=owner)

        uploaded_skills: List[str] = []
        upload_details: Dict[str, Any] = {}

        for file in files:
            file_name = file.filename or "skill_archive.zip"
            limit = 64 * 1024 * 1024
            file_buffer = await file.read(limit + 1)
            if len(file_buffer) > limit:
                raise HTTPException(413, "A skill archive may be at most 64 MiB")
            # Web uploads are data. Dependency installation belongs inside the user's session.
            try:
                upload_result = manager.upload_skill_archive(file_name, file_buffer, install_dependencies=actor is None)
            finally:
                _invalidate_skill_catalog(owner)
            for skill_name in upload_result.get("uploaded_skills", []):
                if skill_name not in uploaded_skills:
                    uploaded_skills.append(skill_name)
            upload_details[file_name] = upload_result

        return UploadSkillsResponse(
            uploaded_skills=uploaded_skills,
            upload_details=upload_details,
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Skill archive uploaded successfully",
        )
    except HTTPException as e:
        raise e
    except (ValueError, PermissionError) as e:
        raise HTTPException(400 if isinstance(e, ValueError) else 403, str(e)) from e
    except Exception as e:
        raise_http_exception(
            AgentOperatorResultCode.AGENT_RESULT_CODE_CREATE_FAILED,
            f"Failed to upload skill archive: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
