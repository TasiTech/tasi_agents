from __future__ import annotations

import copy
import os
import subprocess
import uuid
from pathlib import Path

import pytest
import yaml

import src.common.config as config_module
from src.common.config import (
    CONFIG_ENV_OVERRIDES,
    RUNTIME_CONFIG_DB_KEY,
    g_config,
    get_base_config_path,
    get_local_config_path,
    get_workspace_config_path,
    normalize_llms_config,
    read_local_config,
    write_local_config,
)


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
    *CONFIG_ENV_OVERRIDES.keys(),
}


class FakeDatabaseClient:
    def __init__(self) -> None:
        self.values = {}

    def get(self, key, default=None):
        return copy.deepcopy(self.values.get(key, default))

    def set(self, key, value, *args, **kwargs):
        self.values[key] = copy.deepcopy(value)
        return True


@pytest.fixture(autouse=True)
def runtime_db(monkeypatch):
    for env_name in APP_ENV_OVERRIDES:
        monkeypatch.delenv(env_name, raising=False)
    fake = FakeDatabaseClient()
    monkeypatch.setattr(config_module, "_get_runtime_config_client", lambda: fake)
    return fake


@pytest.mark.parametrize("path", [r"D:\workspace\tasi_agents\workspace", "D:/workspace/tasi_agents/workspace"])
def test_wsl_maps_windows_workspace_from_runtime_db(monkeypatch, runtime_db, tmp_path, path):
    from src.agent.tools import workspace_paths

    root = tmp_path.resolve()
    target = root / "workspace"
    monkeypatch.setenv("RUNTIME_ROOT", str(root))
    runtime_db.set(RUNTIME_CONFIG_DB_KEY, {"workspace": {"base_path": path}})
    monkeypatch.setattr(config_module, "_running_in_wsl", lambda: True)

    def wslpath(command, **kwargs):
        assert command[:2] == ["/usr/bin/wslpath", "-u"]
        return (str(target) if command[2] == path else command[2]) + "\n"

    monkeypatch.setattr(subprocess, "check_output", wslpath)
    config = read_local_config()
    assert config["workspace"]["base_path"] == str(target)
    monkeypatch.setattr(workspace_paths, "g_config", config)
    assert workspace_paths.get_user_workspace_root("test", create=True) == target / "test"
    assert list(root.iterdir()) == [target]


def test_wsl_rejects_unmapped_drive_before_creating_workspace(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(config_module, "_running_in_wsl", lambda: True)

    def unavailable(command, **kwargs):
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(subprocess, "check_output", unavailable)
    with pytest.raises(ValueError, match="drive Z:"):
        config_module.expand_runtime_path(r"Z:\missing\workspace")
    assert not list(tmp_path.iterdir())


def test_default_workspace_round_trip_across_runtime_roots(monkeypatch, tmp_path):
    monkeypatch.setenv("RUNTIME_ROOT", str(tmp_path / "first"))
    config = config_module.build_effective_config({})
    saved = config_module.compact_config(config)
    assert saved["workspace"]["base_path"] == "workspace"
    monkeypatch.setenv("RUNTIME_ROOT", str(tmp_path / "second"))
    reloaded = config_module.build_effective_config(saved)
    assert Path(reloaded["workspace"]["base_path"]) == tmp_path / "second" / "workspace"
    custom = str(tmp_path / "other")
    assert config_module.compact_config({"workspace": {"base_path": custom}})["workspace"]["base_path"] == custom


def test_quoted_windows_path_keeps_backslashes():
    assert config_module._unquote_dotenv_value(r'"D:\workspace\tasi_agents\workspace"') == (
        r"D:\workspace\tasi_agents\workspace"
    )


@pytest.mark.skipif(os.name != "nt", reason="Windows path semantics")
def test_windows_maps_standard_wsl_drive_path():
    assert config_module.expand_runtime_path("/mnt/d/app/workspace") == Path(r"D:\app\workspace")


def test_config_loads_base_then_workspace_override(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_layering")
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
                "knowledge_base": {
                    "retrieval": {
                        "type": "rt_hybrid",
                        "top_k": 3,
                        "threshold": 0.1,
                    }
                },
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
                "knowledge_base": {"retrieval": {"top_k": 9}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))

    try:
        config = read_local_config()

        assert get_base_config_path() == base_config_path.resolve()
        assert get_workspace_config_path() == workspace_config_path.resolve()
        assert get_local_config_path() == workspace_config_path.resolve()
        assert config["llms"] == {
            "workspace-model": {"vendor": "deepseek"}
        }
        assert config["knowledge_base"]["retrieval"] == {
            "type": "rt_hybrid",
            "top_k": 9,
            "threshold": 0.1,
        }
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_config_write_updates_workspace_override(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_write_layer")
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
            {"llms": {"old-workspace-model": {"vendor": "deepseek"}}},
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))

    try:
        config = read_local_config()
        config["llms"] = {"new-workspace-model": {"vendor": "openai"}}

        updated = write_local_config(config)

        base_saved = yaml.safe_load(base_config_path.read_text(encoding="utf-8"))
        workspace_saved = yaml.safe_load(workspace_config_path.read_text(encoding="utf-8"))
        assert base_saved["llms"] == {"base-model": {"vendor": "openai"}}
        assert workspace_saved["llms"] == {
            "new-workspace-model": {"vendor": "openai"}
        }
        assert updated["llms"] == {"new-workspace-model": {"vendor": "openai"}}
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_empty_workspace_llms_keeps_base_llms(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_empty_llms")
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
                "llms": {"deepseek-chat": {"vendor": "deepseek"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    workspace_config_path.write_text(
        yaml.safe_dump({"llms": {}}, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))

    try:
        config = read_local_config()

        assert config["llms"] == {"deepseek-chat": {"vendor": "deepseek"}}
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_env_overrides_config_files(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_env_layer")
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
                "memory": {"top_k": 5},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "base-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    workspace_config_path.write_text(
        yaml.safe_dump(
            {
                "log": {"log_level": "ERROR"},
                "memory": {"top_k": 9},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "ui-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    monkeypatch.setenv("MEMORY_TOP_K", "7")
    monkeypatch.setenv("LLM_NAME", "deepseek-chat")
    monkeypatch.setenv("LLM_API_KEY", "env-key")
    monkeypatch.setenv("DOCUMENT_PARSER_TYPE", "paddleocr")
    monkeypatch.setenv("DOCUMENT_PARSER_IMAGE_MODE", "parser")
    monkeypatch.setenv("DOCUMENT_IMAGE_CAPTION_ENABLED", "true")
    monkeypatch.setenv("DOCUMENT_IMAGE_CAPTION_SOURCE", "parser_json")
    monkeypatch.setenv("DOCUMENT_IMAGE_CAPTION_PARSER_JSON_MAX_CHARS", "600")
    monkeypatch.setenv("PADDLEOCR_MODE", "local")
    monkeypatch.setenv("PADDLEOCR_DEVICE", "cpu")
    monkeypatch.setenv("PADDLEOCR_PIPELINE_VERSION", "v1.5")
    monkeypatch.setenv("PADDLEOCR_VL_REC_MODEL_DIR", "/models/paddleocr-vl")
    monkeypatch.setenv("PADDLEOCR_LAYOUT_DETECTION_MODEL_DIR", "/models/layout")
    monkeypatch.setenv("PADDLEOCR_REQUIRE_LOCAL_MODELS", "true")
    monkeypatch.setenv("PADDLEOCR_IDLE_TIMEOUT_SECONDS", "120")
    monkeypatch.setenv("PADDLEOCR_VL_REC_SERVER_URL", "http://127.0.0.1:15555/v1")
    monkeypatch.setenv("PADDLEOCR_VL_REC_API_MODEL_NAME", "PaddleOCR-VL-1.6-0.9B")
    monkeypatch.setenv("PADDLEOCR_VL_REC_API_KEY", "api-key")
    monkeypatch.setenv("PADDLEOCR_VL_REC_MAX_CONCURRENCY", "4")
    monkeypatch.setenv("PADDLEOCR_USE_LAYOUT_DETECTION", "false")
    monkeypatch.setenv("PADDLEOCR_USE_DOC_ORIENTATION_CLASSIFY", "true")
    monkeypatch.setenv("PADDLEOCR_USE_DOC_UNWARPING", "true")
    monkeypatch.setenv("PADDLEOCR_USE_CHART_RECOGNITION", "true")
    monkeypatch.setenv("PADDLEOCR_USE_SEAL_RECOGNITION", "true")
    monkeypatch.setenv("PADDLEOCR_USE_OCR_FOR_IMAGE_BLOCK", "true")
    monkeypatch.setenv("PADDLEOCR_EXTRA_ARGS", '["--foo","bar"]')

    try:
        config = read_local_config()

        assert config["log"]["log_level"] == "WARNING"
        assert config["memory"]["top_k"] == 7
        assert config["llms"]["deepseek-chat"]["api_key"] == "env-key"
        assert config["document"]["parser"]["type"] == "paddleocr"
        assert config["document"]["parser"]["image_mode"] == "parser"
        assert config["document"]["image_caption"]["enabled"] is True
        assert config["document"]["image_caption"]["source"] == "parser_json"
        assert config["document"]["image_caption"]["params"]["parser_json_max_chars"] == 600
        assert config["document"]["parser"]["paddleocr"]["mode"] == "local"
        assert config["document"]["parser"]["paddleocr"]["device"] == "cpu"
        assert config["document"]["parser"]["paddleocr"]["pipeline_version"] == "v1.5"
        assert config["document"]["parser"]["paddleocr"]["vl_rec_model_dir"] == "/models/paddleocr-vl"
        assert config["document"]["parser"]["paddleocr"]["layout_detection_model_dir"] == "/models/layout"
        assert config["document"]["parser"]["paddleocr"]["require_local_models"] is True
        assert config["document"]["parser"]["paddleocr"]["idle_timeout_seconds"] == 120
        assert config["document"]["parser"]["paddleocr"]["vl_rec_server_url"] == "http://127.0.0.1:15555/v1"
        assert config["document"]["parser"]["paddleocr"]["vl_rec_api_model_name"] == "PaddleOCR-VL-1.6-0.9B"
        assert config["document"]["parser"]["paddleocr"]["vl_rec_api_key"] == "api-key"
        assert config["document"]["parser"]["paddleocr"]["vl_rec_max_concurrency"] == 4
        assert config["document"]["parser"]["paddleocr"]["use_layout_detection"] is False
        assert config["document"]["parser"]["paddleocr"]["use_doc_orientation_classify"] is True
        assert config["document"]["parser"]["paddleocr"]["use_doc_unwarping"] is True
        assert config["document"]["parser"]["paddleocr"]["use_chart_recognition"] is True
        assert config["document"]["parser"]["paddleocr"]["use_seal_recognition"] is True
        assert config["document"]["parser"]["paddleocr"]["use_ocr_for_image_block"] is True
        assert config["document"]["parser"]["paddleocr"]["extra_args"] == ["--foo", "bar"]
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_database_runtime_config_wins_over_env_and_config_files(monkeypatch, runtime_db) -> None:
    root = _make_local_tmp_dir("config_db_layer")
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
                "memory": {"top_k": 5},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "base-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    workspace_config_path.write_text(
        yaml.safe_dump(
            {
                "log": {"log_level": "ERROR"},
                "memory": {"top_k": 9},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "workspace-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    runtime_db.values[RUNTIME_CONFIG_DB_KEY] = {
        "log": {"log_level": "CRITICAL"},
        "memory": {"top_k": 11},
        "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "db-key"}},
    }
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    monkeypatch.setenv("MEMORY_TOP_K", "7")
    monkeypatch.setenv("LLM_NAME", "deepseek-chat")
    monkeypatch.setenv("LLM_API_KEY", "env-key")

    try:
        config = read_local_config()

        assert config["log"]["log_level"] == "CRITICAL"
        assert config["memory"]["top_k"] == 11
        assert config["llms"]["deepseek-chat"]["api_key"] == "db-key"
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_database_url_overrides_sqlite_path(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_database_url_sqlite")
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    db_path = root / "custom" / "runtime.db"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "database": {"type": "sqlite"},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("DATABASE_TYPE", "sqlite")
    monkeypatch.setenv("DATABASE_URL", str(db_path))

    try:
        config = read_local_config()

        assert config["database"]["type"] == "sqlite"
        assert config["database"]["sqlite"]["db_path"] == str(db_path.resolve())
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_runtime_root_expands_root_env_paths(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_runtime_root_paths")
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "runtime_workspace"
    db_path = workspace_dir / "runtime.db"
    log_path = root / "runtime_log"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "database": {"type": "sqlite"},
                "llms": {"base-model": {"vendor": "openai"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("RUNTIME_ROOT", str(root))
    monkeypatch.setenv("CONFIG_FILE", "${RUNTIME_ROOT}/config/config.yaml")
    monkeypatch.setenv("WORKSPACE_BASE_PATH", "${RUNTIME_ROOT}/runtime_workspace")
    monkeypatch.setenv("LOG_PATH", "${RUNTIME_ROOT}/runtime_log")
    monkeypatch.setenv("DATABASE_TYPE", "sqlite")
    monkeypatch.setenv("DATABASE_URL", "${RUNTIME_ROOT}/runtime_workspace/runtime.db")

    try:
        config = read_local_config()

        assert get_base_config_path() == base_config_path.resolve()
        assert get_workspace_config_path() == (workspace_dir / "config.yaml").resolve()
        assert config["workspace"]["base_path"] == str(workspace_dir.resolve())
        assert config["log"]["log_path"] == str(log_path.resolve())
        assert config["database"]["sqlite"]["db_path"] == str(db_path.resolve())
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_generic_llm_env_can_define_another_model(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_generic_llm")
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "base-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("LLM_NAME", "gpt-4o")
    monkeypatch.setenv("LLM_VENDOR", "openai")
    monkeypatch.setenv("LLM_BASE_URL", "https://api.openai.com/v1")
    monkeypatch.setenv("LLM_API_KEY", "openai-key")
    monkeypatch.setenv("LLM_SEQUENCE_LENGTH", "128000")

    try:
        config = read_local_config()

        assert config["llms"]["gpt-4o"] == {
            "vendor": "openai",
            "base_url": "https://api.openai.com/v1",
            "api_key": "openai-key",
            "sequence_length": 128000,
        }
        assert config["default_llm"] == "gpt-4o"
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_llms_config_env_replaces_model_registry(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_llms_config")
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "llms": {"deepseek-chat": {"vendor": "deepseek", "api_key": "base-key"}},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv(
        "LLMS_CONFIG",
        '{"qwen-plus":{"vendor":"qwen","base_url":"https://dashscope.aliyuncs.com/compatible-mode/v1","api_key":"qwen-key"}}',
    )

    try:
        config = read_local_config()

        assert config["llms"] == {
            "qwen-plus": {
                "vendor": "qwen",
                "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "api_key": "qwen-key",
            }
        }
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_database_url_overrides_redis_config(monkeypatch) -> None:
    root = _make_local_tmp_dir("config_database_url_redis")
    base_config_path = root / "config" / "config.yaml"
    workspace_dir = root / "workspace"
    original_global_config = copy.deepcopy(g_config)

    base_config_path.parent.mkdir(parents=True, exist_ok=True)
    workspace_dir.mkdir(parents=True, exist_ok=True)
    base_config_path.write_text(
        yaml.safe_dump(
            {
                "workspace": {"base_path": str(workspace_dir)},
                "database": {"type": "sqlite"},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(base_config_path))
    monkeypatch.setenv("DATABASE_URL", "redis://:secret@redis.local:6380/2")
    monkeypatch.setenv("DATABASE_MAX_CONNECTIONS", "30")

    try:
        config = read_local_config()

        assert config["database"]["type"] == "redis"
        assert config["database"]["redis"] == {
            "host": "redis.local",
            "port": 6380,
            "password": "secret",
            "db": 2,
            "max_connections": 30,
        }
    finally:
        g_config.clear()
        g_config.update(original_global_config)


def test_normalize_llms_config_repairs_misindented_single_model() -> None:
    assert normalize_llms_config(
        {
            "deepseek-v4-pro": None,
            "vendor": "deepseek",
            "base_url": "https://soildapi.com/v1",
            "api_key": "test-key",
            "model_name": "legacy-field",
            "supports_tools": True,
        }
    ) == {
        "deepseek-v4-pro": {
            "vendor": "deepseek",
            "base_url": "https://soildapi.com/v1",
            "api_key": "test-key",
        }
    }


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
