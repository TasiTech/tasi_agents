import json
import os
import re
import subprocess
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict
from urllib.parse import unquote, urlparse

import yaml
from pydantic import BaseModel, UUID4, TypeAdapter
from .startup_settings import IDENTITY_FIELDS, read_profile


DEFAULT_WORKSPACE_DIRNAME = "workspace"
DEFAULT_CONFIG_FILENAME = "config.yaml"
DEFAULT_LOG_DIRNAME = "log"
DEFAULT_SQLITE_FILENAME = "database.db"
DEFAULT_LOG_LEVEL = "DEBUG"
RUNTIME_CONFIG_DB_KEY = "system:runtime_config"
CONFIG_ENV_OVERRIDES: dict[str, tuple[str, ...]] = {
    "ASR_TYPE": ("asr", "type"),
    "ASR_API_KEY": ("asr", "api_key"),
    "ASR_MODEL": ("asr", "model"),
    "ASR_AUDIO_FORMAT": ("asr", "audio_format"),
    "ASR_SAMPLE_RATE": ("asr", "sample_rate"),
    "ASR_BASE_URL": ("asr", "base_url"),
    "TTS_TYPE": ("tts", "type"),
    "TTS_API_KEY": ("tts", "api_key"),
    "TTS_BASE_URL": ("tts", "base_url"),
    "TTS_MODEL": ("tts", "model"),
    "TTS_MODE": ("tts", "mode"),
    "TTS_VOICE": ("tts", "voice"),
    "TTS_CANTONESE_MODEL": ("tts", "cantonese_model"),
    "TTS_CANTONESE_VOICE": ("tts", "cantonese_voice"),
    "TTS_AUDIO_FORMAT": ("tts", "aformat"),
    "TTS_VOLUME": ("tts", "volume"),
    "TTS_SPEECH_RATE": ("tts", "speech_rate"),
    "TTS_PITCH_RATE": ("tts", "pitch_rate"),
    "TTS_SAMPLE_RATE": ("tts", "sample_rate"),
    "TTS_CHANNELS": ("tts", "channels"),
    "TTS_FORMAT": ("tts", "format"),
    "MEMORY_BACKEND": ("memory", "backend"),
    "MEMORY_TOP_K": ("memory", "top_k"),
    "CRON_TIMEZONE": ("cron", "timezone"),
    "CRON_POLL_INTERVAL_SECONDS": ("cron", "poll_interval_seconds"),
    "KNOWLEDGE_BASE_SERVER_URL": ("knowledge_base", "server_url"),
    "KNOWLEDGE_BASE_DB_TYPE": ("knowledge_base", "db", "type"),
    "KNOWLEDGE_BASE_RETRIEVAL_TYPE": ("knowledge_base", "retrieval", "type"),
    "KNOWLEDGE_BASE_RETRIEVAL_TOP_K": ("knowledge_base", "retrieval", "top_k"),
    "KNOWLEDGE_BASE_RETRIEVAL_THRESHOLD": ("knowledge_base", "retrieval", "threshold"),
    "DOCUMENT_PARSER_TYPE": ("document", "parser", "type"),
    "DOCUMENT_PARSER_IMAGE_MODE": ("document", "parser", "image_mode"),
    "MINERU_BACKEND": ("document", "parser", "mineru", "backend"),
    "MINERU_SERVER_URL": ("document", "parser", "mineru", "server_url"),
    "PADDLEOCR_MODE": ("document", "parser", "paddleocr", "mode"),
    "PADDLEOCR_VL_REC_MODE": ("document", "parser", "paddleocr", "mode"),
    "PADDLEOCR_VL_REC_BACKEND": ("document", "parser", "paddleocr", "vl_rec_backend"),
    "PADDLEOCR_VL_REC_SERVER_URL": ("document", "parser", "paddleocr", "vl_rec_server_url"),
    "PADDLEOCR_VL_REC_MODEL_NAME": ("document", "parser", "paddleocr", "vl_rec_model_name"),
    "PADDLEOCR_VL_REC_API_MODEL_NAME": ("document", "parser", "paddleocr", "vl_rec_api_model_name"),
    "PADDLEOCR_VL_REC_API_KEY": ("document", "parser", "paddleocr", "vl_rec_api_key"),
    "PADDLEOCR_VL_REC_MAX_CONCURRENCY": ("document", "parser", "paddleocr", "vl_rec_max_concurrency"),
    "PADDLEOCR_DEVICE": ("document", "parser", "paddleocr", "device"),
    "PADDLEOCR_PIPELINE_VERSION": ("document", "parser", "paddleocr", "pipeline_version"),
    "PADDLEOCR_VL_REC_MODEL_DIR": ("document", "parser", "paddleocr", "vl_rec_model_dir"),
    "PADDLEOCR_LAYOUT_DETECTION_MODEL_DIR": ("document", "parser", "paddleocr", "layout_detection_model_dir"),
    "PADDLEOCR_REQUIRE_LOCAL_MODELS": ("document", "parser", "paddleocr", "require_local_models"),
    "PADDLEOCR_IDLE_TIMEOUT_SECONDS": ("document", "parser", "paddleocr", "idle_timeout_seconds"),
    "PADDLEOCR_CACHE_HOME": ("document", "parser", "paddleocr", "cache_home"),
    "PADDLEOCR_USE_LAYOUT_DETECTION": ("document", "parser", "paddleocr", "use_layout_detection"),
    "PADDLEOCR_USE_DOC_ORIENTATION_CLASSIFY": ("document", "parser", "paddleocr", "use_doc_orientation_classify"),
    "PADDLEOCR_USE_DOC_UNWARPING": ("document", "parser", "paddleocr", "use_doc_unwarping"),
    "PADDLEOCR_USE_CHART_RECOGNITION": ("document", "parser", "paddleocr", "use_chart_recognition"),
    "PADDLEOCR_USE_SEAL_RECOGNITION": ("document", "parser", "paddleocr", "use_seal_recognition"),
    "PADDLEOCR_USE_OCR_FOR_IMAGE_BLOCK": ("document", "parser", "paddleocr", "use_ocr_for_image_block"),
    "PADDLEOCR_EXTRA_ARGS": ("document", "parser", "paddleocr", "extra_args"),
    "DOCUMENT_DOC_STORE_MODE": ("document", "doc_store_mode"),
    "DOCUMENT_CHUNK_MODE": ("document", "chunk_mode"),
    "DOCUMENT_ENGINE_FILE_SIZE": ("document", "engine_file_size"),
    "DOCUMENT_ENGINE_PAGE_SIZE": ("document", "engine_page_size"),
    "DOCUMENT_MAX_PAGE_SIZE": ("document", "max_page_size"),
    "DOCUMENT_MARKER_ENGINE_BATCH_SIZE": ("document", "marker_engine_bs"),
    "DOCUMENT_PICTURE_WIDTH": ("document", "pic_width"),
    "DOCUMENT_INDEX_IMAGES": ("document", "index_images"),
    "DOCUMENT_IMAGE_CAPTION_ENABLED": ("document", "image_caption", "enabled"),
    "DOCUMENT_IMAGE_CAPTION_SOURCE": ("document", "image_caption", "source"),
    "DOCUMENT_IMAGE_CAPTION_MODEL": ("document", "image_caption", "model_name"),
    "DOCUMENT_IMAGE_CAPTION_BASE_URL": ("document", "image_caption", "params", "base_url"),
    "DOCUMENT_IMAGE_CAPTION_ENDPOINT": ("document", "image_caption", "params", "endpoint"),
    "DOCUMENT_IMAGE_CAPTION_API_KEY": ("document", "image_caption", "params", "api_key"),
    "DOCUMENT_IMAGE_CAPTION_TIMEOUT": ("document", "image_caption", "params", "timeout"),
    "DOCUMENT_IMAGE_CAPTION_PARSER_JSON_MAX_CHARS": ("document", "image_caption", "params", "parser_json_max_chars"),
    "DOCUMENT_IMAGE_CAPTION_PROMPT": ("document", "image_caption", "params", "prompt"),
    "IMAGE_MODEL_NAME": ("image", "model_name"),
    "IMAGE_BASE_URL": ("image", "params", "base_url"),
    "IMAGE_ENDPOINT": ("image", "params", "endpoint"),
    "IMAGE_API_KEY": ("image", "params", "api_key"),
    "IMAGE_EMBEDDING_DIM": ("image", "params", "embedding_dim"),
    "IMAGE_TIMEOUT": ("image", "params", "timeout"),
    "IMAGE_API_FORMAT": ("image", "params", "api_format"),
    "DEFAULT_LIVE_MODEL": ("default_live_model",),
    "TASI_SESSION_TTL": ("access", "session_seconds"),
    "TASI_COOKIE_SECURE": ("access", "secure_cookies"),
    "TASI_ALLOWED_ORIGINS": ("access", "allowed_origins"),
    "TASI_ALLOW_REGISTRATION": ("access", "allow_registration"),
    "TASI_INTERNAL_API_PORT": ("knowledge_base", "internal_api_port"),
    "TASI_KB_ACCESS_TOKEN": ("knowledge_base", "access_token"),
    "TASI_ONLYOFFICE_URL": ("office_preview", "viewer_url"),
    "TASI_ONLYOFFICE_SOURCE_URL": ("office_preview", "storage_url"),
    "TASI_ONLYOFFICE_JWT_SECRET": ("office_preview", "jwt_secret"),
}
REPLACE_ON_OVERRIDE_TOP_LEVEL_KEYS = {"llms", "live_models"}
REMOVED_LLM_CONFIG_FIELDS = {
    "model_name",
    "api_key_name",
    "supports_tools",
    "supports_tool_choice",
    "max_tokens",
}
LLM_GENERATION_LIMITS = {
    "temperature": (0, 2),
    "top_p": (0, 1),
    "max_completion_tokens": (1, 2**31 - 1),
    "frequency_penalty": (-2, 2),
    "presence_penalty": (-2, 2),
}
LLM_CONFIG_FIELD_NAMES = {
    "vendor",
    "provider",
    "base_url",
    "api_key",
    "headers",
    "extra_body",
    "generation",
    "timeout",
    "stream_timeout",
    "max_retries",
    "retry_delay",
    "retry_backoff",
    "retry_status_codes",
    "supports_response_format",
    "retry_without_response_format_on_timeout",
    "sequence_length",
}
PRESERVED_CONFIG_SECTIONS = {
    "workspace",
    "asr",
    "tts",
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
    "access",
    "office_preview",
}
_DOTENV_LOADED = False
_boot_profile: dict[str, Any] = {}
_DRIVE_PATH = re.compile(r"^[A-Za-z]:[\\/]")


def _running_in_wsl() -> bool:
    return sys.platform == "linux" and "microsoft" in os.uname().release.lower()


def expand_runtime_path(value: str) -> Path:
    """Translate shared Windows/WSL settings before resolving relative paths."""
    value = os.path.expandvars(os.path.expanduser(value))
    if _DRIVE_PATH.match(value) and _running_in_wsl():
        # Use WSL's mount table, including custom automount roots. Never let
        # pathlib join an unmapped drive to the Linux current directory.
        try:
            mapped = subprocess.check_output(
                ["/usr/bin/wslpath", "-u", value],
                text=True, stderr=subprocess.PIPE, timeout=5,
            ).rstrip("\r\n")
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f"Cannot resolve Windows drive {value[:2]} in WSL") from exc
        if not Path(mapped).is_absolute():
            raise ValueError(f"Invalid WSL mapping for Windows drive {value[:2]}")
        return Path(mapped)
    if os.name == "nt":
        mount = re.fullmatch(r"/mnt/([a-zA-Z])(?:/(.*))?", value)
        if mount:
            return Path(f"{mount[1]}:/{mount[2] or ''}")
    return Path(value)


def get_runtime_root() -> Path:
    runtime_root = os.getenv("RUNTIME_ROOT")
    if runtime_root:
        return expand_runtime_path(runtime_root).resolve()

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parents[2]


def _source_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _strip_dotenv_comment(value: str) -> str:
    quote: str | None = None
    escaped = False
    for index, char in enumerate(value):
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if quote:
            if char == quote:
                quote = None
            continue
        if char in {"'", '"'}:
            quote = char
            continue
        if char == "#" and (index == 0 or value[index - 1].isspace()):
            return value[:index].rstrip()
    return value


def _unquote_dotenv_value(value: str) -> str:
    value = _strip_dotenv_comment(value.strip())
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        quote = value[0]
        value = value[1:-1]
        if quote == '"':
            if _DRIVE_PATH.match(value):
                # In a path such as D:\workspace\tasi_agents, \t is not a tab.
                return value.replace(r"\\", "\\")
            value = (
                value.replace(r"\n", "\n")
                .replace(r"\r", "\r")
                .replace(r"\t", "\t")
                .replace(r"\"", '"')
                .replace(r"\\", "\\")
            )
    return value


def _load_dotenv_file() -> None:
    global _DOTENV_LOADED
    if _DOTENV_LOADED or os.environ.get("TASI_VM_WORKER") == "1":
        return
    _DOTENV_LOADED = True

    candidate_paths = []
    if os.getenv("TASI_DISABLE_DOTENV") != "1":
        if os.getenv("RUNTIME_ROOT"):
            candidate_paths.append(get_runtime_root() / ".env")
        if getattr(sys, "frozen", False):
            candidate_paths.append(Path(sys.executable).resolve().parent / ".env")
        candidate_paths.extend([_source_root() / ".env", Path.cwd() / ".env"])

    seen_paths: set[Path] = set()
    for dotenv_path in candidate_paths:
        dotenv_path = dotenv_path.resolve()
        if dotenv_path in seen_paths:
            continue
        seen_paths.add(dotenv_path)
        if not dotenv_path.exists():
            continue
        with dotenv_path.open("r", encoding="utf-8-sig") as file_obj:
            for raw_line in file_obj:
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("export "):
                    line = line[len("export ") :].lstrip()
                if "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                if not key or key.startswith("#"):
                    continue
                os.environ.setdefault(key, _unquote_dotenv_value(value))
    _boot_profile.update(read_profile())
    for key in IDENTITY_FIELDS | {"RUNTIME_ROOT", "CONFIG_FILE"}:
        if key in _boot_profile:
            os.environ[key] = _boot_profile[key]


def _resolve_default_config_path() -> Path:
    _load_dotenv_file()
    config_from_env = os.getenv("CONFIG_FILE")
    if config_from_env:
        config_path = expand_runtime_path(config_from_env)
        if not config_path.is_absolute():
            config_path = get_runtime_root() / config_path
        return config_path.resolve()

    return (get_runtime_root() / "config" / DEFAULT_CONFIG_FILENAME).resolve()


def _as_dict(value: Any) -> Dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}


def normalize_llms_config(llms: Any) -> Dict[str, Any]:
    if not isinstance(llms, dict):
        return {}

    model_names = [
        str(key)
        for key, value in llms.items()
        if key not in LLM_CONFIG_FIELD_NAMES and key not in REMOVED_LLM_CONFIG_FIELDS
    ]
    misplaced_fields = {
        key: value
        for key, value in llms.items()
        if key in LLM_CONFIG_FIELD_NAMES and value is not None
    }
    if len(model_names) == 1 and misplaced_fields and not isinstance(llms.get(model_names[0]), dict):
        llms = {model_names[0]: misplaced_fields}

    normalized: Dict[str, Any] = {}
    for model_name, value in llms.items():
        if model_name in LLM_CONFIG_FIELD_NAMES or model_name in REMOVED_LLM_CONFIG_FIELDS:
            continue
        if not isinstance(value, dict):
            continue
        next_value = dict(value)
        for field in REMOVED_LLM_CONFIG_FIELDS:
            next_value.pop(field, None)
        normalized[str(model_name)] = next_value
    return normalized


def _read_yaml_config_file(config_path: Path) -> Dict[str, Any]:
    if not config_path.exists():
        return {}

    with config_path.open("r", encoding="utf-8") as file_obj:
        config = yaml.safe_load(file_obj) or {}

    if not isinstance(config, dict):
        raise ValueError(f"Config file must contain a mapping: {config_path}")
    return config


def _deep_merge_config(base: Dict[str, Any] | None, override: Dict[str, Any] | None) -> Dict[str, Any]:
    merged = deepcopy(base or {})
    for key, override_value in (override or {}).items():
        base_value = merged.get(key)
        if key in REPLACE_ON_OVERRIDE_TOP_LEVEL_KEYS:
            if key == "llms":
                normalized_override = normalize_llms_config(override_value)
                normalized_base = normalize_llms_config(base_value)
                merged[key] = normalized_override or normalized_base
            else:
                merged[key] = deepcopy(override_value)
        elif isinstance(base_value, dict) and isinstance(override_value, dict):
            merged[key] = _deep_merge_config(base_value, override_value)
        else:
            merged[key] = deepcopy(override_value)
    return merged


def _parse_env_value(value: str) -> Any:
    value = os.path.expandvars(value)
    if value == "":
        return ""
    try:
        return yaml.safe_load(value)
    except yaml.YAMLError:
        return value


def _set_config_path_value(config: Dict[str, Any], path: tuple[str, ...], value: Any) -> None:
    current = config
    for segment in path[:-1]:
        next_value = current.get(segment)
        if not isinstance(next_value, dict):
            next_value = {}
            current[segment] = next_value
        current = next_value
    current[path[-1]] = value


def _apply_named_env_overrides(config: Dict[str, Any]) -> None:
    _load_dotenv_file()
    for env_name, path in CONFIG_ENV_OVERRIDES.items():
        value = os.getenv(env_name)
        if value in (None, ""):
            continue
        _set_config_path_value(config, path, _parse_env_value(value))


def _apply_database_env_overrides(config: Dict[str, Any]) -> None:
    database_url = os.getenv("DATABASE_URL")
    database_type_env = os.getenv("DATABASE_TYPE")
    database_config = _as_dict(config.get("database"))
    database_type = str(database_type_env or database_config.get("type") or "sqlite")
    database_config["type"] = database_type

    if database_url:
        if database_type == "redis" or database_url.startswith(("redis://", "rediss://")):
            parsed_url = urlparse(database_url)
            redis_config = _as_dict(database_config.get("redis"))
            if parsed_url.hostname:
                redis_config["host"] = parsed_url.hostname
            if parsed_url.port:
                redis_config["port"] = parsed_url.port
            if parsed_url.password:
                redis_config["password"] = unquote(parsed_url.password)
            if parsed_url.path and parsed_url.path != "/":
                redis_config["db"] = int(parsed_url.path.lstrip("/"))
            database_config["type"] = "redis"
            database_config["redis"] = redis_config
        else:
            sqlite_config = _as_dict(database_config.get("sqlite"))
            sqlite_config["db_path"] = database_url
            database_config["type"] = "sqlite"
            database_config["sqlite"] = sqlite_config

    redis_env_mapping = (
        ("DATABASE_HOST", "host"),
        ("DATABASE_PORT", "port"),
        ("DATABASE_PASSWORD", "password"),
        ("DATABASE_DB", "db"),
        ("DATABASE_MAX_CONNECTIONS", "max_connections"),
    )
    redis_config = _as_dict(database_config.get("redis"))
    for env_name, key in redis_env_mapping:
        value = os.getenv(env_name)
        if value in (None, ""):
            continue
        redis_config[key] = _parse_env_value(value)
        database_config["type"] = "redis"
    if redis_config:
        database_config["redis"] = redis_config

    config["database"] = database_config


def _apply_llm_env_overrides(config: Dict[str, Any]) -> None:
    llms_config_value = os.getenv("LLMS_CONFIG")
    if llms_config_value:
        parsed_llms_config = _parse_env_value(llms_config_value)
        if not isinstance(parsed_llms_config, dict):
            raise ValueError("LLMS_CONFIG must be a YAML/JSON object keyed by model name.")
        config["llms"] = normalize_llms_config(parsed_llms_config)

    llm_env_mapping = (
        ("LLM_VENDOR", "vendor"),
        ("LLM_PROVIDER", "provider"),
        ("LLM_BASE_URL", "base_url"),
        ("LLM_API_KEY", "api_key"),
        ("LLM_HEADERS", "headers"),
        ("LLM_EXTRA_BODY", "extra_body"),
        ("LLM_TIMEOUT", "timeout"),
        ("LLM_STREAM_TIMEOUT", "stream_timeout"),
        ("LLM_MAX_RETRIES", "max_retries"),
        ("LLM_RETRY_DELAY", "retry_delay"),
        ("LLM_RETRY_BACKOFF", "retry_backoff"),
        ("LLM_RETRY_STATUS_CODES", "retry_status_codes"),
        ("LLM_SUPPORTS_RESPONSE_FORMAT", "supports_response_format"),
        ("LLM_SEQUENCE_LENGTH", "sequence_length"),
    )
    env_values = {
        field: _parse_env_value(value)
        for env_name, field in llm_env_mapping
        if (value := os.getenv(env_name)) not in (None, "")
    }
    llm_name = os.getenv("LLM_NAME")
    if not llm_name and env_values:
        existing_llms = normalize_llms_config(config.get("llms"))
        if len(existing_llms) == 1:
            llm_name = next(iter(existing_llms))
        else:
            raise ValueError("LLM_NAME is required when configuring LLM_* variables for multiple models.")

    if llm_name:
        llms = normalize_llms_config(config.get("llms"))
        model_config = _as_dict(llms.get(llm_name))
        model_config.update(env_values)
        llms[llm_name] = model_config
        config["llms"] = llms
        config["default_llm"] = llm_name


def _apply_live_model_env_overrides(config: Dict[str, Any]) -> None:
    live_model_env_mapping = (
        ("LIVE_MODEL_VENDOR", "vendor"),
        ("LIVE_MODEL_PROVIDER", "provider"),
        ("LIVE_MODEL_BASE_URL", "base_url"),
        ("LIVE_MODEL_API_KEY", "api_key"),
        ("LIVE_MODEL_HEADERS", "headers"),
        ("LIVE_MODEL_EXTRA_BODY", "extra_body"),
        ("LIVE_MODEL_TIMEOUT", "timeout"),
        ("LIVE_MODEL_STREAM_TIMEOUT", "stream_timeout"),
        ("LIVE_MODEL_MAX_RETRIES", "max_retries"),
        ("LIVE_MODEL_RETRY_DELAY", "retry_delay"),
        ("LIVE_MODEL_RETRY_BACKOFF", "retry_backoff"),
        ("LIVE_MODEL_RETRY_STATUS_CODES", "retry_status_codes"),
        ("LIVE_MODEL_SUPPORTS_RESPONSE_FORMAT", "supports_response_format"),
        ("LIVE_MODEL_SEQUENCE_LENGTH", "sequence_length"),
    )
    env_values = {
        field: _parse_env_value(value)
        for env_name, field in live_model_env_mapping
        if (value := os.getenv(env_name)) not in (None, "")
    }
    live_model_name = os.getenv("LIVE_MODEL_NAME")
    if not live_model_name and env_values:
        existing_live_models = normalize_llms_config(config.get("live_models"))
        if len(existing_live_models) == 1:
            live_model_name = next(iter(existing_live_models))
        else:
            raise ValueError("LIVE_MODEL_NAME is required when configuring LIVE_MODEL_* variables for multiple live models.")

    if live_model_name:
        live_models = normalize_llms_config(config.get("live_models"))
        model_config = _as_dict(live_models.get(live_model_name))
        model_config.update(env_values)
        live_models[live_model_name] = model_config
        config["live_models"] = live_models
        config["default_live_model"] = live_model_name


def _resolve_path(value: Any, *, default: Path, base_root: Path) -> Path:
    if value in (None, ""):
        return default.resolve()

    path = expand_runtime_path(str(value))
    if not path.is_absolute():
        path = (base_root / path).resolve()
    return path.resolve()


def _resolve_workspace_base_path(config: Dict[str, Any]) -> Path:
    workspace_config = _as_dict(config.get("workspace"))
    configured_base_path = workspace_config.get("base_path")
    return _resolve_path(
        configured_base_path,
        default=get_runtime_root() / DEFAULT_WORKSPACE_DIRNAME,
        base_root=get_runtime_root(),
    )


def _resolve_workspace_config_path(config: Dict[str, Any]) -> Path:
    return (_resolve_workspace_base_path(config) / DEFAULT_CONFIG_FILENAME).resolve()


def build_effective_config(config: Dict[str, Any] | None) -> Dict[str, Any]:
    effective = deepcopy(config or {})

    runtime_root = get_runtime_root()
    workspace_base_path = _resolve_workspace_base_path(effective)

    workspace_config = _as_dict(effective.get("workspace"))
    workspace_config["base_path"] = str(workspace_base_path)
    effective["workspace"] = workspace_config

    log_config = _as_dict(effective.get("log"))
    log_config["log_level"] = str(log_config.get("log_level") or DEFAULT_LOG_LEVEL)
    log_config["log_path"] = str(
        _resolve_path(
            log_config.get("log_path"),
            default=workspace_base_path / DEFAULT_LOG_DIRNAME,
            base_root=runtime_root,
        )
    )
    effective["log"] = log_config

    database_config = _as_dict(effective.get("database"))
    database_type = str(database_config.get("type") or "sqlite")
    database_config["type"] = database_type
    if database_type == "sqlite":
        sqlite_config = _as_dict(database_config.get("sqlite"))
        sqlite_config["db_path"] = str(
            _resolve_path(
                sqlite_config.get("db_path"),
                default=workspace_base_path / DEFAULT_SQLITE_FILENAME,
                base_root=runtime_root,
            )
        )
        database_config["sqlite"] = sqlite_config
    effective["database"] = database_config

    effective["llms"] = normalize_llms_config(effective.get("llms"))
    effective["live_models"] = normalize_llms_config(effective.get("live_models"))

    return effective


def _set_nested_env_override(
    config: Dict[str, Any],
    env_name: str,
    section: str,
    key: str,
) -> None:
    value = os.getenv(env_name)
    if value in (None, ""):
        return
    value = os.path.expandvars(value)
    section_config = _as_dict(config.get(section))
    section_config[key] = value
    config[section] = section_config


def _set_nested_param_env_override(
    config: Dict[str, Any],
    env_name: str,
    section: str,
    key: str,
) -> None:
    value = os.getenv(env_name)
    if value in (None, ""):
        return
    value = os.path.expandvars(value)
    if key in {"timeout", "batch_size", "max_retries", "embedding_dim"}:
        numeric_value = float(value)
        value = int(numeric_value) if numeric_value.is_integer() else numeric_value
    section_config = _as_dict(config.get(section))
    params = _as_dict(section_config.get("params"))
    params[key] = value
    section_config["params"] = params
    config[section] = section_config


def _merge_nested_params_json_env(
    config: Dict[str, Any],
    env_name: str,
    section: str,
) -> None:
    value = os.getenv(env_name)
    if value in (None, ""):
        return
    value = os.path.expandvars(value)
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{env_name} must be valid JSON.") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"{env_name} must be a JSON object.")

    section_config = _as_dict(config.get(section))
    params = _as_dict(section_config.get("params"))
    params.update(parsed)
    section_config["params"] = params
    config[section] = section_config


def _apply_runtime_env_overrides(config: Dict[str, Any]) -> None:
    workspace_base_path = os.getenv("WORKSPACE_BASE_PATH")
    if workspace_base_path:
        workspace_config = _as_dict(config.get("workspace"))
        workspace_config["base_path"] = workspace_base_path
        config["workspace"] = workspace_config

    log_level = os.getenv("LOG_LEVEL")
    log_path = os.getenv("LOG_PATH")
    if log_level or log_path:
        log_config = _as_dict(config.get("log"))
        if log_level:
            log_config["log_level"] = log_level
        if log_path:
            log_config["log_path"] = log_path
        config["log"] = log_config

    _apply_database_env_overrides(config)
    _apply_llm_env_overrides(config)
    _apply_live_model_env_overrides(config)

    for env_name, section, key in (
        ("EMBEDDING_MODEL_NAME", "embedding", "model_name"),
        ("RERANK_MODEL_NAME", "rerank", "model_name"),
        ("IMAGE_MODEL_NAME", "image", "model_name"),
        ("ASR_TYPE", "asr", "type"),
        ("ASR_BASE_URL", "asr", "base_url"),
        ("ASR_API_KEY", "asr", "api_key"),
        ("ASR_MODEL", "asr", "model"),
        ("TTS_TYPE", "tts", "type"),
        ("TTS_BASE_URL", "tts", "base_url"),
        ("TTS_API_KEY", "tts", "api_key"),
        ("TTS_MODEL", "tts", "model"),
        ("TTS_VOICE", "tts", "voice"),
    ):
        _set_nested_env_override(config, env_name, section, key)

    for env_name, section, key in (
        ("EMBEDDING_BASE_URL", "embedding", "base_url"),
        ("EMBEDDING_API_KEY", "embedding", "api_key"),
        ("EMBEDDING_TIMEOUT", "embedding", "timeout"),
        ("EMBEDDING_BATCH_SIZE", "embedding", "batch_size"),
        ("RERANK_BASE_URL", "rerank", "base_url"),
        ("RERANK_API_KEY", "rerank", "api_key"),
        ("RERANK_TIMEOUT", "rerank", "timeout"),
        ("IMAGE_BASE_URL", "image", "base_url"),
        ("IMAGE_ENDPOINT", "image", "endpoint"),
        ("IMAGE_API_KEY", "image", "api_key"),
        ("IMAGE_EMBEDDING_DIM", "image", "embedding_dim"),
        ("IMAGE_TIMEOUT", "image", "timeout"),
        ("IMAGE_API_FORMAT", "image", "api_format"),
    ):
        _set_nested_param_env_override(config, env_name, section, key)

    _merge_nested_params_json_env(config, "EMBEDDING_PARAMS", "embedding")
    _merge_nested_params_json_env(config, "RERANK_PARAMS", "rerank")
    _merge_nested_params_json_env(config, "IMAGE_PARAMS", "image")


def _get_runtime_config_client():
    from src.common.data_base import database_client

    return database_client


def read_runtime_config() -> Dict[str, Any]:
    try:
        value = _get_runtime_config_client().get(RUNTIME_CONFIG_DB_KEY, {})
    except Exception:
        return {}
    return value if isinstance(value, dict) else {}


def write_runtime_config(config: Dict[str, Any]) -> Dict[str, Any]:
    compacted_config = compact_config(config)
    _get_runtime_config_client().set(RUNTIME_CONFIG_DB_KEY, compacted_config)
    return reload_global_config()


def compact_config(config: Dict[str, Any] | None) -> Dict[str, Any]:
    compacted = deepcopy(config or {})
    effective = build_effective_config(compacted)
    log_config = _as_dict(compacted.get("log"))
    log_level = str(log_config.get("log_level") or effective["log"]["log_level"] or DEFAULT_LOG_LEVEL)
    compacted["log"] = {"log_level": log_level}
    if log_config.get("log_path"):
        compacted["log"]["log_path"] = log_config["log_path"]

    database_config = _as_dict(compacted.get("database"))
    database_type = str(database_config.get("type") or effective["database"]["type"] or "sqlite")
    compacted["database"] = {"type": database_type}
    if database_type == "sqlite" and _as_dict(database_config.get("sqlite")).get("db_path"):
        compacted["database"]["sqlite"] = database_config["sqlite"]
    if database_type == "redis":
        redis_config = _as_dict(database_config.get("redis")) or _as_dict(effective["database"].get("redis"))
        if redis_config:
            compacted["database"]["redis"] = redis_config

    if "llms" in compacted:
        compacted["llms"] = normalize_llms_config(compacted.get("llms"))
    if "live_models" in compacted:
        compacted["live_models"] = normalize_llms_config(compacted.get("live_models"))

    for section in PRESERVED_CONFIG_SECTIONS:
        if section in compacted:
            compacted[section] = deepcopy(compacted[section])

    # Settings saves also include the expanded default even when the user only
    # changed a model. Keep that workspace portable between hosts.
    workspace = _as_dict(compacted.get("workspace"))
    if workspace.get("base_path") == str(get_runtime_root() / DEFAULT_WORKSPACE_DIRNAME):
        workspace["base_path"] = DEFAULT_WORKSPACE_DIRNAME
        compacted["workspace"] = workspace

    return compacted


def get_visible_config(config: Dict[str, Any] | None) -> Dict[str, Any]:
    visible = compact_config(config)
    workspace_config = _as_dict((config or {}).get("workspace"))
    visible["workspace"] = {
        "base_path": str(workspace_config.get("base_path") or f"./{DEFAULT_WORKSPACE_DIRNAME}")
    }
    return visible


def load_file_env_config() -> Dict[str, Any]:
    base_config_path = _resolve_default_config_path()
    base_config = _read_yaml_config_file(base_config_path)
    bootstrap_config = deepcopy(base_config)
    _apply_runtime_env_overrides(bootstrap_config)
    _apply_named_env_overrides(bootstrap_config)

    workspace_config_path = _resolve_workspace_config_path(bootstrap_config)
    workspace_config = {}
    if workspace_config_path != base_config_path:
        workspace_config = _read_yaml_config_file(workspace_config_path)

    file_config = _deep_merge_config(base_config, workspace_config)
    _apply_runtime_env_overrides(file_config)
    _apply_named_env_overrides(file_config)
    if "database" in _boot_profile:
        file_config["database"] = deepcopy(_boot_profile["database"])
    return build_effective_config(file_config)


def load_local_config(*, include_database: bool = True):
    effective_config = load_file_env_config()
    if include_database:
        runtime_config = read_runtime_config()
        if runtime_config:
            effective_config = _deep_merge_config(effective_config, runtime_config)
            if "database" in _boot_profile:
                effective_config["database"] = deepcopy(_boot_profile["database"])
            effective_config = build_effective_config(effective_config)
    return effective_config


def get_base_config_path() -> Path:
    return _resolve_default_config_path()


def get_workspace_config_path() -> Path:
    base_config = _read_yaml_config_file(_resolve_default_config_path())
    _apply_runtime_env_overrides(base_config)
    _apply_named_env_overrides(base_config)
    return _resolve_workspace_config_path(base_config)


def get_local_config_path() -> Path:
    return get_workspace_config_path()


def read_local_config() -> Dict[str, Any]:
    return load_local_config() or {}


def named_setting(section: str, key: str, env_name: str, default: Any = None) -> Any:
    overrides = _as_dict(_settings_overrides.get(section))
    if key in overrides:
        return overrides[key]
    value = os.getenv(env_name)
    return value if value is not None else _as_dict(g_config.get(section)).get(key, default)


def write_local_config(config: Dict[str, Any]) -> Dict[str, Any]:
    config_path = get_local_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    compacted_config = compact_config(config)

    with config_path.open("w", encoding="utf-8") as file_obj:
        yaml.safe_dump(compacted_config, file_obj, sort_keys=False, allow_unicode=True)

    return reload_global_config()


def reload_global_config(*, include_database: bool = True) -> Dict[str, Any]:
    runtime = read_runtime_config() if include_database else {}
    if "database" in _boot_profile:
        runtime = {**runtime, "database": _boot_profile["database"]}
    next_config = build_effective_config(_deep_merge_config(load_file_env_config(), runtime))
    _settings_overrides.clear()
    _settings_overrides.update(runtime)
    g_config.clear()
    g_config.update(next_config)
    try:
        from src.agent.providers.llm import registry as llm_registry

        llm_registry._PROVIDER_CACHE.clear()
    except Exception:
        pass
    return g_config


_settings_overrides: dict[str, Any] = {}
g_config = load_local_config(include_database=False)
