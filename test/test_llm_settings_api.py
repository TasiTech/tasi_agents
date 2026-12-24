from __future__ import annotations

import asyncio
import copy
import uuid
from pathlib import Path

import pytest
import yaml

import src.common.config as config_module
import src.agent.providers.llm.registry as registry_module
from src.api.sys_api.llm_api import UpdateLlmsRequest, get_llms_api, update_llm_configs_api
from src.agent.providers.llm.vllm_provider import VLLMProvider
from src.common.config import RUNTIME_CONFIG_DB_KEY, g_config, read_local_config
from src.common.constants import AgentOperatorResultCode


class FakeDatabaseClient:
    def __init__(self) -> None:
        self.values = {}

    def get(self, key, default=None):
        return copy.deepcopy(self.values.get(key, default))

    def set(self, key, value, *args, **kwargs):
        self.values[key] = copy.deepcopy(value)
        return True


@pytest.fixture
def runtime_db(monkeypatch):
    for env_name in (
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
    ):
        monkeypatch.delenv(env_name, raising=False)
    fake = FakeDatabaseClient()
    monkeypatch.setattr(config_module, "_get_runtime_config_client", lambda: fake)
    return fake


def test_llm_settings_api_reads_and_updates_database_config(monkeypatch, runtime_db) -> None:
    workspace_dir = _make_local_tmp_dir("llm_settings_api")
    config_path = workspace_dir / "config.yaml"
    original_global_config = copy.deepcopy(g_config)
    registry_module._PROVIDER_CACHE.clear()

    initial_config = {
        "workspace": {"base_path": str(workspace_dir)},
        "log": {"log_level": "INFO"},
        "llms": {
            "demo-model": {
                "vendor": "openai",
                "base_url": "https://example.com/v1",
                "api_key": "demo-key",
            }
        },
    }
    config_path.write_text(
        yaml.safe_dump(initial_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    monkeypatch.setenv("CONFIG_FILE", str(config_path))

    try:
        get_resp = asyncio.run(get_llms_api())
        assert get_resp.result_code == AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS
        assert "api_key" not in get_resp.llms["demo-model"]
        assert get_resp.llms["demo-model"]["api_key_configured"] is True
        registry_module.get_llm_provider("demo-model", initial_config["llms"])
        assert "demo-model" in registry_module._PROVIDER_CACHE

        new_llms = {
            "demo-model": {
                "vendor": "vllm",
                "base_url": "http://192.168.12.48:60100/v1",
                "api_key": "updated-key",
                "model_name": "old-model-field",
                "api_key_name": "OLD_API_KEY",
                "supports_tools": True,
                "supports_tool_choice": False,
                "max_tokens": 4096,
            }
        }
        expected_llms = {
            "demo-model": {
                "vendor": "vllm",
                "base_url": "http://192.168.12.48:60100/v1",
                "api_key": "updated-key",
            }
        }
        update_resp = asyncio.run(
            update_llm_configs_api(
                UpdateLlmsRequest(
                    user_id="tester",
                    llms=new_llms,
                )
            )
        )

        assert update_resp.result_code == AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS
        assert runtime_db.values[RUNTIME_CONFIG_DB_KEY]["llms"] == expected_llms

        saved_config = read_local_config()
        assert saved_config["llms"] == expected_llms
        assert saved_config["log"]["log_level"] == initial_config["log"]["log_level"]
        assert g_config["llms"] == expected_llms
        assert g_config["log"]["log_level"] == initial_config["log"]["log_level"]
        assert registry_module._PROVIDER_CACHE == {}
        assert isinstance(registry_module.get_llm_provider("demo-model", g_config["llms"]), VLLMProvider)
    finally:
        registry_module._PROVIDER_CACHE.clear()
        g_config.clear()
        g_config.update(original_global_config)


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
