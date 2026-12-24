from pathlib import Path
from copy import deepcopy
from typing import Annotated, Any, Dict, Optional

from fastapi import HTTPException, status
from pydantic import Field
import yaml

from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.agent.tools.workspace_paths import get_user_workspace_root, sync_user_resources
from src.common.config import get_local_config_path, normalize_llms_config, read_local_config, write_runtime_config
from src.common.constants import AgentOperatorResultCode
from src.api.security import current_user, require_admin
from src.api.settings_security import clear_secrets, preserve_secrets, public_settings, redact_config


USER_SETTINGS_KEYS = {"channels", "theme"}
USER_SETTINGS_DB_KEY_PREFIX = "system:user_settings:"
ALLOWED_SETTINGS_KEYS = {
    "workspace",
    "log",
    "database",
    "asr",
    "tts",
    "llms",
    "default_llm",
    "memory",
    "cron",
    "knowledge_base",
    "document",
    "channels",
    "theme",
    "brand",
    "webui",
    "embedding",
    "rerank",
    "image",
    "live_models",
    "default_live_model",
}


class GetSettingsResponse(BaseResponse):
    settings: Dict[str, Any]


class UpdateSettingsRequest(BaseRequest):
    settings: Dict[str, Any]
    clear_secrets: list[list[str]] = Field(default_factory=list)


def sanitize_settings(settings: Dict[str, Any] | None) -> Dict[str, Any]:
    if not isinstance(settings, dict):
        return {}

    sanitized = {key: value for key, value in settings.items() if key in ALLOWED_SETTINGS_KEYS}
    if "llms" in sanitized:
        sanitized["llms"] = normalize_llms_config(sanitized.get("llms"))
    if "live_models" in sanitized:
        sanitized["live_models"] = normalize_llms_config(sanitized.get("live_models"))
    return sanitized


def _deep_merge(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]:
    merged = dict(base or {})
    for key, value in (override or {}).items():
        current = merged.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            merged[key] = _deep_merge(current, value)
        else:
            merged[key] = value
    return merged


def _get_user_settings_path(user_id: Optional[str], *, create: bool = False) -> Optional[Path]:
    if not user_id:
        return None
    user_root = get_user_workspace_root(user_id, create=create)
    if user_root is None:
        return None
    return user_root / "config.yaml"


def _read_yaml_config(path: Optional[Path]) -> Dict[str, Any]:
    if path is None or not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data if isinstance(data, dict) else {}


def _get_settings_db_client():
    from src.common.data_base import database_client

    return database_client


def _get_user_settings_db_key(user_id: str) -> str:
    return f"{USER_SETTINGS_DB_KEY_PREFIX}{user_id}"


def _read_user_settings_from_db(user_id: Optional[str]) -> Dict[str, Any]:
    if not user_id:
        return {}
    try:
        data = _get_settings_db_client().get(_get_user_settings_db_key(user_id), {})
    except Exception:
        return {}
    return sanitize_settings(data if isinstance(data, dict) else {})


def read_user_settings(user_id: Optional[str]) -> Dict[str, Any]:
    db_settings = _read_user_settings_from_db(user_id)
    if db_settings:
        return db_settings
    return sanitize_settings(_read_yaml_config(_get_user_settings_path(user_id)))


def write_user_settings(user_id: str, settings: Dict[str, Any]) -> Dict[str, Any]:
    current = read_user_settings(user_id)
    next_settings = {
        **current,
        **{key: value for key, value in sanitize_settings(settings).items() if key in USER_SETTINGS_KEYS},
    }
    _get_settings_db_client().set(_get_user_settings_db_key(user_id), next_settings)
    return next_settings


def merge_user_settings(settings: Dict[str, Any], user_id: Optional[str]) -> Dict[str, Any]:
    user_settings = {key: value for key, value in read_user_settings(user_id).items() if key in USER_SETTINGS_KEYS}
    if not user_settings:
        return settings
    return _deep_merge(settings, user_settings)


async def get_settings_api(user_id: Optional[str] = None):
    try:
        if user_id:
            sync_user_resources(user_id)
        config = read_local_config()
        merged = merge_user_settings(sanitize_settings(config), user_id)
        actor = current_user()
        if actor is not None and actor["role"] != "admin":
            # Channel credentials are personal; never merge global channel secrets
            # into an ordinary user's response.
            visible = public_settings(merged)
            personal = read_user_settings(actor["user_id"])
            if "channels" in personal:
                visible["channels"] = redact_config(personal["channels"], include_secret_placeholders=False)
        else:
            visible = redact_config(merged, include_secret_placeholders=False)
        return GetSettingsResponse(
            settings=visible,
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Success",
        )
    except HTTPException:
        raise
    except Exception:
        raise_http_exception(
            AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED,
            "Failed to get settings",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def update_settings_api(req: Annotated[UpdateSettingsRequest, "UpdateSettingsRequest description"]):
    try:
        config = read_local_config()
        next_settings = sanitize_settings(req.settings or {})
        actor = current_user()
        if actor is not None and actor["role"] != "admin":
            if set(req.settings) - USER_SETTINGS_KEYS or any(not path or path[0] not in USER_SETTINGS_KEYS for path in req.clear_secrets):
                require_admin()
        effective = merge_user_settings(config, req.user_id)
        if actor is not None and actor["role"] != "admin":
            effective = read_user_settings(actor["user_id"])
        next_settings = preserve_secrets(next_settings, effective)
        user_updates = {key: value for key, value in next_settings.items() if key in USER_SETTINGS_KEYS}
        shared_updates = {key: value for key, value in next_settings.items() if key not in USER_SETTINGS_KEYS}
        # A clear operation is explicit and can never be inferred from an empty input.
        for path in req.clear_secrets:
            if not path:
                raise HTTPException(400, "Invalid credential path")
            target = user_updates if path[0] in USER_SETTINGS_KEYS else shared_updates
            if path[0] not in target and path[0] in effective:
                target[path[0]] = deepcopy(effective[path[0]])
            clear_secrets(target, [path])
        config.update(shared_updates)
        if not req.user_id:
            config.update(user_updates)
        runtime_config = write_runtime_config(config) if shared_updates or not req.user_id else config
        if "log" in shared_updates:
            from src.common.log import apply_runtime_log_config

            apply_runtime_log_config(runtime_config)
        if req.user_id:
            sync_user_resources(req.user_id)
            if user_updates:
                write_user_settings(req.user_id, user_updates)
        response = await get_settings_api(req.user_id)
        response.result_message = "Settings updated successfully"
        return response
    except HTTPException:
        raise
    except Exception:
        raise_http_exception(
            AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED,
            "Failed to update settings",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
