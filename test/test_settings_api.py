from __future__ import annotations

import asyncio
import copy
import logging

import pytest
import yaml

import src.api.sys_api.settings_api as settings_module
import src.common.config as config_module
from src.doc_processor import doc_processor as doc_processor_module
from src.api.sys_api.settings_api import (
    USER_SETTINGS_DB_KEY_PREFIX,
    UpdateSettingsRequest,
    get_settings_api,
    sanitize_settings,
    update_settings_api,
)
from src.common.config import (
    CONFIG_ENV_OVERRIDES,
    RUNTIME_CONFIG_DB_KEY,
    compact_config,
    g_config,
    get_local_config_path,
    read_local_config,
)
from src.common.constants import AgentOperatorResultCode


APP_ENV_OVERRIDES = {
    "CONFIG_FILE",
    "RUNTIME_ROOT",
    "WORKSPACE_BASE_PATH",
    "LOG_LEVEL",
    "LOG_PATH",
    "DATABASE_TYPE",
    "DATABASE_URL",
    "DATABASE_HOST",
    "DATABASE_PORT",
    "DATABASE_PASSWORD",
    "DATABASE_DB",
    "DATABASE_MAX_CONNECTIONS",
    "LLMS_CONFIG",
    "LLM_NAME",
    "LLM_VENDOR",
    "LLM_PROVIDER",
    "LLM_BASE_URL",
    "LLM_API_KEY",
    "LLM_HEADERS",
    "LLM_EXTRA_BODY",
    "LLM_TIMEOUT",
    "LLM_MAX_RETRIES",
    "LLM_RETRY_DELAY",
    "LLM_RETRY_BACKOFF",
    "LLM_RETRY_STATUS_CODES",
    "LLM_SUPPORTS_RESPONSE_FORMAT",
    "LLM_SEQUENCE_LENGTH",
    "LIVE_MODEL_NAME",
    "LIVE_MODEL_VENDOR",
    "LIVE_MODEL_PROVIDER",
    "LIVE_MODEL_BASE_URL",
    "LIVE_MODEL_API_KEY",
    "LIVE_MODEL_HEADERS",
    "LIVE_MODEL_EXTRA_BODY",
    "LIVE_MODEL_TIMEOUT",
    "LIVE_MODEL_MAX_RETRIES",
    "LIVE_MODEL_RETRY_DELAY",
    "LIVE_MODEL_RETRY_BACKOFF",
    "LIVE_MODEL_RETRY_STATUS_CODES",
    "LIVE_MODEL_SUPPORTS_RESPONSE_FORMAT",
    "LIVE_MODEL_SEQUENCE_LENGTH",
    "EMBEDDING_MODEL_NAME",
    "EMBEDDING_BASE_URL",
    "EMBEDDING_API_KEY",
    "EMBEDDING_PARAMS",
    "EMBEDDING_TIMEOUT",
    "EMBEDDING_BATCH_SIZE",
    "RERANK_MODEL_NAME",
    "RERANK_BASE_URL",
    "RERANK_API_KEY",
    "RERANK_PARAMS",
    "RERANK_TIMEOUT",
    "PADDLEOCR_CACHE_HOME",
    *CONFIG_ENV_OVERRIDES.keys(),
}


def test_startup_settings_are_editable_without_returning_credentials(monkeypatch, tmp_path):
    from src.common import startup_settings

    path = startup_settings.profile_path(tmp_path)
    monkeypatch.setattr(startup_settings, "profile_path", lambda: path)
    monkeypatch.setenv("WEBUI_PORT", "8501")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "bootstrap-fixture-secret")
    config = {"embedding": {"params": {"timeout": 12, "headers": {"X-Secret": "header-fixture-secret"}}}}
    monkeypatch.setattr(settings_module, "read_local_config", lambda: copy.deepcopy(config))
    monkeypatch.setattr(settings_module, "read_user_settings", lambda user_id: {})
    monkeypatch.setattr(settings_module, "current_user", lambda: {"role": "admin", "user_id": "admin"})
    response = asyncio.run(get_settings_api("admin"))
    assert response.settings["startup"]["WEBUI_PORT"] == "8501"
    assert response.settings["startup"]["DEFAULT_ADMIN_PASSWORD_configured"] is True
    assert response.settings["embedding"] == {"params": {"timeout": 12}, "extra_params_configured": True}
    assert "fixture-secret" not in response.model_dump_json()
    monkeypatch.setattr(settings_module, "sync_user_resources", lambda *args: None)
    response = asyncio.run(update_settings_api(UpdateSettingsRequest(user_id="admin", settings={"startup": {
        "WEBUI_PORT": 8801, "DEFAULT_ADMIN_PASSWORD": "replacement-fixture-secret",
    }})))
    assert response.settings["startup"]["WEBUI_PORT"] == 8801
    assert startup_settings.read_profile()["DEFAULT_ADMIN_PASSWORD"] == "replacement-fixture-secret"
    assert "replacement-fixture-secret" not in response.model_dump_json()
    monkeypatch.setattr(settings_module, "current_user", lambda: {"role": "user", "user_id": "alice"})
    assert "startup" not in asyncio.run(get_settings_api("alice")).settings


def test_startup_database_uses_saved_connection_before_database_initialization(monkeypatch, settings_db, tmp_path):
    from src.common import startup_settings

    path = startup_settings.profile_path(tmp_path)
    database = {"type": "redis", "redis": {"host": "redis.internal", "db": 2, "max_connections": 36}}
    startup_settings.save_profile({"API_PORT": 12001, "database": database}, path)
    with pytest.raises(ValueError):
        startup_settings.save_profile({"API_PORT": 70000}, path)
    profile = startup_settings.read_profile(path)
    assert profile["API_PORT"] == 12001
    monkeypatch.setattr(config_module, "_boot_profile", profile)
    monkeypatch.setenv("DATABASE_URL", "sqlite.db")
    assert config_module.load_local_config(include_database=False)["database"] == profile["database"]
    settings_db.values[RUNTIME_CONFIG_DB_KEY] = {"database": {"type": "sqlite"}}
    assert config_module.read_local_config()["database"] == profile["database"]


class FakeDatabaseClient:
    def __init__(self) -> None:
        self.values = {}

    def get(self, key, default=None):
        return copy.deepcopy(self.values.get(key, default))

    def set(self, key, value, *args, **kwargs):
        self.values[key] = copy.deepcopy(value)
        return True


@pytest.fixture
def settings_db(monkeypatch):
    for env_name in APP_ENV_OVERRIDES:
        monkeypatch.delenv(env_name, raising=False)
    fake = FakeDatabaseClient()
    monkeypatch.setattr(config_module, "_get_runtime_config_client", lambda: fake)
    monkeypatch.setattr(settings_module, "_get_settings_db_client", lambda: fake)
    return fake


def test_sanitize_settings_filters_unknown_keys_and_normalizes_llms() -> None:
    sanitized = sanitize_settings(
        {
            "llms": {
                "demo-model": {
                    "vendor": "openai",
                    "model_name": "legacy",
                    "supports_tools": True,
                }
            },
            "theme": {"mode": "light"},
            "unsafe": {"value": True},
        }
    )

    assert sanitized == {
        "llms": {"demo-model": {"vendor": "openai"}},
        "theme": {"mode": "light"},
    }


def test_compact_config_preserves_workspace_settings_sections() -> None:
    compacted = compact_config(
        {
            "workspace": {"base_path": "D:/tmp/workspace"},
            "webui": {"host": "127.0.0.1", "port": 10706},
            "channels": {"email": {"enabled": False}},
            "theme": {"mode": "light", "density": "compact"},
            "brand": {
                "name": "Acme Agents",
                "short_name": "Acme",
                "logo_text": "AC",
                "tagline_zh": "智能体空间",
                "tagline_en": "WORKSPACE",
            },
            "asr": {"type": "openai", "model": "whisper-1"},
            "tts": {"type": "openai", "voice": "alloy"},
            "embedding": {"type": "remote", "model_name": "bge-large-zh"},
            "image": {"embedding_url": "http://127.0.0.1:8000/embed", "embedding_dim": 768},
            "knowledge_base": {
                "db": {
                    "type": "elastic_search",
                    "url": "http://127.0.0.1:9200",
                    "key": "demo-key",
                    "username": "elastic",
                    "password": "secret",
                    "persist_directory": "D:/tmp/kbs",
                }
            },
            "llms": {"demo-model": {"vendor": "openai"}},
        }
    )

    assert compacted["workspace"]["base_path"] == "D:/tmp/workspace"
    assert compacted["webui"]["port"] == 10706
    assert compacted["channels"]["email"]["enabled"] is False
    assert compacted["theme"]["density"] == "compact"
    assert compacted["brand"]["name"] == "Acme Agents"
    assert compacted["brand"]["logo_text"] == "AC"
    assert compacted["asr"]["model"] == "whisper-1"
    assert compacted["tts"]["voice"] == "alloy"
    assert compacted["embedding"]["model_name"] == "bge-large-zh"
    assert compacted["image"]["embedding_dim"] == 768
    assert compacted["knowledge_base"]["db"]["type"] == "elastic_search"
    assert compacted["knowledge_base"]["db"]["url"] == "http://127.0.0.1:9200"


def test_settings_api_reads_files_and_writes_database_config(monkeypatch, settings_db, tmp_path) -> None:
    root = tmp_path
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    workspace_config_path = workspace_dir / "config.yaml"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "log": {"log_level": "INFO"},
                "llms": {"base-model": {"vendor": "openai"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    workspace_config_path.write_text(
        yaml.safe_dump(
            {
                "llms": {"workspace-model": {"vendor": "deepseek"}},
                "theme": {"mode": "light"},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("DOCUMENT_PARSER_TYPE", "mineru")

    try:
        get_resp = asyncio.run(get_settings_api())
        assert get_resp.result_code == AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS
        assert "config_path" not in get_resp.model_dump()
        assert get_local_config_path() == workspace_config_path.resolve()
        assert get_resp.settings["llms"] == {"workspace-model": {"vendor": "deepseek"}}

        update_resp = asyncio.run(
            update_settings_api(
                UpdateSettingsRequest(
                    user_id="tester",
                    settings={
                        "webui": {"host": "127.0.0.1", "port": 10706, "user_id": "111111"},
                        "channels": {"email": {"enabled": True, "host": "smtp.example.com"}},
                        "theme": {"mode": "light", "density": "comfortable"},
                        "brand": {
                            "name": "Demo Console",
                            "short_name": "Demo",
                            "logo_text": "DC",
                            "logo_url": "https://example.com/logo.png",
                            "tagline_zh": "演示空间",
                            "tagline_en": "DEMO SPACE",
                        },
                        "embedding": {
                            "model_name": "bge-large-zh",
                            "params": {
                                "base_url": "https://example.com/v1",
                                "api_key": "embedding-key",
                                "timeout": 60,
                                "batch_size": 10,
                                "dimensions": 1024,
                            },
                        },
                        "rerank": {
                            "model_name": "qwen3-rerank",
                            "params": {
                                "base_url": "https://dashscope.aliyuncs.com/compatible-api/v1/reranks",
                                "api_key": "rerank-key",
                                "timeout": 60,
                            },
                        },
                        "image": {
                            "model_name": "qwen3-vl-embedding",
                            "params": {
                                "endpoint": "https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding",
                                "api_key": "image-key",
                                "api_format": "dashscope_multimodal",
                                "embedding_dim": 1024,
                                "dimension": 1024,
                                "timeout": 60,
                            },
                        },
                        "document": {
                            "parser": {
                                "type": "paddleocr",
                                "paddleocr": {
                                    "vl_rec_backend": "vllm-server",
                                    "vl_rec_server_url": "http://127.0.0.1:15555/v1",
                                    "vl_rec_model_name": "PaddleOCR-VL-0.9B",
                                },
                            },
                            "image_caption": {
                                "enabled": True,
                                "model_name": "qwen3.6-27b",
                                "params": {
                                    "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
                                    "api_key": "caption-key",
                                    "timeout": 600,
                                    "temperature": 0.2,
                                    "max_tokens": 256,
                                    "enable_thinking": False,
                                    "prompt": "caption prompt",
                                },
                            },
                        },
                        "knowledge_base": {
                            "db": {
                                "type": "chroma",
                                "url": "http://127.0.0.1:8000",
                                "persist_directory": "D:/tmp/chroma",
                            },
                            "retrieval": {"type": "rt_hybrid", "top_k": 6, "threshold": 0.2},
                        },
                        "llms": {"new-model": {"vendor": "openai", "model_name": "legacy"}},
                        "unsafe": {"ignored": True},
                    },
                )
            )
        )

        assert update_resp.result_code == AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS
        saved = settings_db.values[RUNTIME_CONFIG_DB_KEY]
        user_saved = settings_db.values[f"{USER_SETTINGS_DB_KEY_PREFIX}tester"]
        assert "unsafe" not in saved
        assert saved["webui"]["user_id"] == "111111"
        assert saved["theme"] == {"mode": "light"}
        assert "channels" not in saved
        assert saved["brand"]["name"] == "Demo Console"
        assert saved["brand"]["logo_text"] == "DC"
        assert not (workspace_dir / "tester" / "config.yaml").exists()
        assert user_saved["channels"]["email"]["enabled"] is True
        assert user_saved["channels"]["email"]["host"] == "smtp.example.com"
        assert user_saved["theme"]["density"] == "comfortable"
        assert saved["embedding"]["model_name"] == "bge-large-zh"
        assert saved["embedding"]["params"]["dimensions"] == 1024
        assert saved["rerank"]["model_name"] == "qwen3-rerank"
        assert saved["rerank"]["params"]["timeout"] == 60
        assert saved["image"]["model_name"] == "qwen3-vl-embedding"
        assert saved["image"]["params"]["embedding_dim"] == 1024
        assert saved["document"]["parser"]["type"] == "paddleocr"
        assert doc_processor_module.document_parser_type() == "paddleocr"
        assert saved["document"]["image_caption"]["enabled"] is True
        assert saved["document"]["image_caption"]["params"]["timeout"] == 600
        assert saved["document"]["image_caption"]["params"]["temperature"] == 0.2
        assert saved["document"]["image_caption"]["params"]["max_tokens"] == 256
        assert saved["document"]["image_caption"]["params"]["enable_thinking"] is False
        assert saved["document"]["image_caption"]["params"]["prompt"] == "caption prompt"
        assert saved["knowledge_base"]["db"]["type"] == "chroma"
        assert saved["knowledge_base"]["db"]["persist_directory"] == "D:/tmp/chroma"
        assert saved["knowledge_base"]["retrieval"]["top_k"] == 6
        assert saved["llms"] == {"new-model": {"vendor": "openai"}}
        assert read_local_config()["webui"]["host"] == "127.0.0.1"
        assert update_resp.settings["channels"]["email"]["enabled"] is True
        assert update_resp.settings["theme"]["density"] == "comfortable"
        assert update_resp.settings["brand"]["tagline_en"] == "DEMO SPACE"
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_settings_update_applies_log_level_to_runtime_logger(monkeypatch, settings_db, tmp_path) -> None:
    root = tmp_path
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    original_global_config = copy.deepcopy(g_config)
    root_logger = logging.getLogger()
    original_level = root_logger.level
    original_handlers = list(root_logger.handlers)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "log": {"log_level": "INFO"},
                "llms": {"base-model": {"vendor": "openai"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))

    try:
        root_logger.setLevel(logging.INFO)
        for handler in root_logger.handlers:
            handler.setLevel(logging.INFO)

        update_resp = asyncio.run(
            update_settings_api(
                UpdateSettingsRequest(
                    settings={
                        "log": {"log_level": "DEBUG"},
                    },
                )
            )
        )

        assert update_resp.result_code == AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS
        assert g_config["log"]["log_level"] == "DEBUG"
        assert root_logger.level == logging.DEBUG
        assert root_logger.handlers
        assert all(handler.level == logging.DEBUG for handler in root_logger.handlers)
    finally:
        for handler in root_logger.handlers:
            handler.close()
        root_logger.handlers.clear()
        for handler in original_handlers:
            root_logger.addHandler(handler)
        root_logger.setLevel(original_level)
        g_config.clear()
        g_config.update(original_global_config)


def test_saved_live_model_selection_overrides_environment_defaults(monkeypatch, settings_db, tmp_path) -> None:
    root = tmp_path
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "live_models": {"deepseek-chat": {"vendor": "deepseek", "api_key": "old-key"}},
                "default_live_model": "deepseek-chat",
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    settings_db.values[RUNTIME_CONFIG_DB_KEY] = {
        "live_models": {"deepseek-chat": {"vendor": "deepseek", "api_key": "runtime-key"}},
        "default_live_model": "deepseek-chat",
    }
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("LIVE_MODEL_NAME", "qwen3.6-flash")
    monkeypatch.setenv("LIVE_MODEL_VENDOR", "qwen")
    monkeypatch.setenv("LIVE_MODEL_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    monkeypatch.setenv("LIVE_MODEL_API_KEY", "qwen-key")
    monkeypatch.setenv("DEFAULT_LIVE_MODEL", "qwen3.6-flash")

    try:
        get_resp = asyncio.run(get_settings_api())

        assert get_resp.settings["default_live_model"] == "deepseek-chat"
        assert get_resp.settings["live_models"]["deepseek-chat"] == {
            "vendor": "deepseek",
            "api_key_configured": True,
        }
    finally:
        g_config.clear()
        g_config.update(original_global_config)
