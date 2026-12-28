import asyncio
from pathlib import Path
from copy import deepcopy
from typing import Annotated, Any, Dict, Optional
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import HTTPException, Response, status
from pydantic import Field
import yaml

from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.agent.tools.workspace_paths import get_user_workspace_root, sync_user_resources
from src.common.config import get_local_config_path, normalize_llms_config, read_local_config, write_runtime_config
from src.common.constants import AgentOperatorResultCode
from src.common.startup_settings import read_profile, save_profile, startup_values
from src.api.security import current_user, require_admin
from src.api.settings_security import clear_secrets, preserve_secrets, public_brand, public_settings, redact_config
from src.api.sys_api.llm_api import validate_generation_settings


USER_SETTINGS_KEYS = {"channels", "theme"}
USER_SETTINGS_DB_KEY_PREFIX = "system:user_settings:"
_PROVIDER_PARAMS = {"provider", "vendor", "base_url", "endpoint", "url", "api_key", "timeout",
                    "batch_size", "dimensions", "dimension", "embedding_dim", "api_format"}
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
    "access",
    "office_preview",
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


def _settings_form(config, *, admin):
    form = deepcopy(config)
    for name in ("embedding", "rerank", "image"):
        section = form.get(name)
        if isinstance(section, dict) and isinstance(section.get("params"), dict):
            params = section["params"]
            section["extra_params"] = {key: params.pop(key) for key in list(params) if key not in _PROVIDER_PARAMS}
    if admin:
        form["startup"] = startup_values()
        if pending := read_profile().get("database"):
            form["database"] = pending
    return form


def _validate_shared_settings(updates):
    for section in ("llms", "live_models"):
        validate_generation_settings(updates.get(section, {}))
    try:
        access = updates.get("access", {})
        if access:
            if "session_seconds" in access and not 300 <= int(access["session_seconds"]) <= 86400:
                raise ValueError
            if any(key in access and type(access[key]) is not bool for key in ("secure_cookies", "allow_registration")):
                raise ValueError
            origins = access.get("allowed_origins", "")
            origins = origins if isinstance(origins, list) else origins.replace("\n", ",").split(",")
            for origin in origins:
                if not origin.strip():
                    continue
                url = urlsplit(origin.strip())
                if (url.scheme not in {"http", "https"} or not url.hostname or url.username is not None
                        or url.query or url.fragment or url.path not in {"", "/"} or "*" in origin):
                    raise ValueError
                _ = url.port
        cron = updates.get("cron", {})
        if "timezone" in cron:
            ZoneInfo(cron["timezone"])
        if "poll_interval_seconds" in cron and not 0.2 <= float(cron["poll_interval_seconds"]) <= 3600:
            raise ValueError
        office = updates.get("office_preview", {})
        if office:
            from src.api.onlyoffice import _service_url

            for key in ("viewer_url", "storage_url"):
                if office.get(key):
                    _service_url(office[key])
            if office.get("jwt_secret") and len(office["jwt_secret"].encode()) < 32:
                raise ValueError
        kb = updates.get("knowledge_base", {})
        if "internal_api_port" in kb and not 1 <= int(kb["internal_api_port"]) <= 65535:
            raise ValueError
    except (TypeError, ValueError, AttributeError, ZoneInfoNotFoundError):
        raise HTTPException(400, "Invalid service, schedule or office configuration") from None


async def get_settings_api(user_id: Optional[str] = None):
    return await asyncio.to_thread(_read_settings, user_id)


def get_public_brand_api(response: Response) -> dict[str, dict[str, str]]:
    try:
        brand = public_brand(read_local_config())
    except Exception:
        raise HTTPException(503, "Brand unavailable") from None
    response.headers["Cache-Control"] = "no-store"
    return {"brand": brand}


def _read_settings(user_id: Optional[str]):
    try:
        config = read_local_config()
        actor = current_user()
        merged = _settings_form(merge_user_settings(sanitize_settings(config), user_id),
                                admin=bool(actor and actor["role"] == "admin"))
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
        admin = bool(actor and actor["role"] == "admin")
        effective = _settings_form(merge_user_settings(config, req.user_id), admin=admin)
        if admin and "startup" in req.settings:
            if not isinstance(req.settings["startup"], dict):
                raise HTTPException(400, "Invalid startup configuration")
            next_settings["startup"] = req.settings["startup"]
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
        startup = shared_updates.pop("startup", {})
        changes = {key: value for key, value in startup.items() if effective["startup"].get(key) != value} if startup else {}
        for name in ("embedding", "rerank", "image"):
            section = shared_updates.get(name)
            if isinstance(section, dict) and "extra_params" in section:
                extra = section.pop("extra_params")
                if not isinstance(extra, dict):
                    raise HTTPException(400, "Additional model parameters must be a JSON object")
                if _PROVIDER_PARAMS.intersection(extra):
                    raise HTTPException(400, "Use the individual model fields for standard parameters")
                section["params"] = {**extra, **(section.get("params") or {})}
        _validate_shared_settings(shared_updates)
        if admin and "database" in shared_updates:
            database = shared_updates.pop("database")
            if database != effective.get("database"):
                changes["database"] = database
        if changes:
            try:
                save_profile(changes)
            except ValueError:
                raise HTTPException(400, "Invalid startup configuration") from None
        config.update(shared_updates)
        if not req.user_id:
            config.update(user_updates)
        runtime_config = write_runtime_config(config) if shared_updates or not req.user_id else config
        if "log" in shared_updates:
            from src.common.log import apply_runtime_log_config

            apply_runtime_log_config(runtime_config)
        if "cron" in shared_updates:
            from src.agent.cron.service import CronServiceRegistry

            CronServiceRegistry.apply_settings(runtime_config["cron"])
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
