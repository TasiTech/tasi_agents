import asyncio
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import yaml

from src.agent import base_agent as base_agent_module
from src.agent.agents_manager import AgentsManager
from src.common import g_config
from src.api.sys_api.agent_api import (
    UpdateAgentSettingsRequest,
    get_agent_settings_api,
    get_tools_api,
    update_agent_settings_api,
)


def test_agent_model_fields_are_not_saved_or_returned() -> None:
    workspace_dir = _make_local_tmp_dir("agents_manager")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "demo_agent",
                "agent_class": "BaseAgent",
                "model": "old-agent-model",
                "model_name": "old-agent-model-name",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": False,
                "_config_key": "builtin_simple",
            },
            "demo_agent",
        )

        saved_path = manager.user_agents_dir / "demo_agent.yaml"
        saved_config = yaml.safe_load(saved_path.read_text(encoding="utf-8"))
        loaded_config = manager.load_agent_config("demo_agent")

        assert "model" not in saved_config
        assert "model_name" not in saved_config
        assert "_config_key" not in saved_config
        assert "model" not in loaded_config
        assert "model_name" not in loaded_config
        assert "_config_key" not in loaded_config
        assert saved_path.parent == manager.user_agents_dir
    finally:
        g_config["workspace"] = original_workspace


def test_get_tools_api_excludes_skill_tools(monkeypatch, development_tools) -> None:
    def tool(name: str):
        return SimpleNamespace(
            name=name,
            display_name=name,
            description=f"{name} description",
            parameters={"type": "object", "properties": {}},
        )

    manager = SimpleNamespace(
        tools=[tool("shell")],
        function_tools=[tool("function_tool")],
        skill_tools=[tool("skill_tool")],
    )
    monkeypatch.setattr("src.api.sys_api.agent_api.ToolsManager.get_instance", lambda user_id=None: manager)

    response = asyncio.run(get_tools_api("tester"))

    assert [item["name"] for item in response.tools] == ["function_tool", "shell"]


def test_builtin_agents_sync_to_user_workspace() -> None:
    workspace_dir = _make_local_tmp_dir("agents_sync")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")

        assert manager.inner_agents_dir == (Path.cwd() / "resource" / "agents").resolve()
        assert (manager.user_agents_dir / "simple.yaml").exists()
        assert manager.load_agent_config("simple") is not None
    finally:
        g_config["workspace"] = original_workspace


def test_builtin_agent_defaults_fill_missing_user_agent_fields() -> None:
    workspace_dir = _make_local_tmp_dir("agents_builtin_defaults")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        rag_path = manager.user_agents_dir / "rag.yaml"
        rag_path.write_text(
            yaml.safe_dump(
                {
                    "name": "rag",
                    "agent_class": "RAGAgent",
                    "description": "old user copy",
                    "instruction": "Use the knowledge base.",
                    "memory": True,
                    "top_k": 5,
                    "knowledge_base_only": False,
                    "use_knowledge_base": False,
                    "doc_ids": ["doc_a"],
                    "response_instruction": "Old refusal text.",
                },
                sort_keys=False,
                allow_unicode=True,
            ),
            encoding="utf-8",
        )

        loaded_config = manager.load_agent_config("rag")

        assert loaded_config["description"] == "old user copy"
        assert loaded_config["top_k"] == 5
        assert loaded_config["knowledge_base_only"] is False
        assert "use_knowledge_base" not in loaded_config
        assert "doc_ids" not in loaded_config
        assert "response_instruction" not in loaded_config
        assert loaded_config["refusal_instruction"] == "Old refusal text."
    finally:
        g_config["workspace"] = original_workspace


def test_agent_loading_does_not_fallback_to_resource_dir() -> None:
    workspace_dir = _make_local_tmp_dir("agents_user_only")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        user_simple = manager.user_agents_dir / "simple.yaml"

        assert user_simple.exists()
        user_simple.unlink()

        assert (manager.inner_agents_dir / "simple.yaml").exists()
        assert manager.load_agent_config("simple") is None
        assert "simple" not in manager.load_all_agents_configs()
    finally:
        g_config["workspace"] = original_workspace


def test_load_agent_config_falls_back_to_configured_name() -> None:
    workspace_dir = _make_local_tmp_dir("agents_config_name")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "my_rag_agent",
                "agent_class": "RAGAgent",
                "description": "demo",
                "instruction": "Use the knowledge base.",
                "tools": [],
                "memory": True,
            },
            "rag",
        )

        loaded_config = manager.load_agent_config("my_rag_agent")
        all_configs = manager.load_all_agents_configs()

        assert loaded_config is not None
        assert loaded_config["name"] == "my_rag_agent"
        assert loaded_config["agent_class"] == "RAGAgent"
        assert all_configs["my_rag_agent"]["_config_key"] == "my_rag_agent"
        assert (manager.user_agents_dir / "my_rag_agent.yaml").exists()
        assert not (manager.user_agents_dir / "rag.yaml").exists()
    finally:
        g_config["workspace"] = original_workspace


def test_save_agent_renames_yaml_file_to_match_agent_name() -> None:
    workspace_dir = _make_local_tmp_dir("agents_rename")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "old_agent",
                "agent_class": "BaseAgent",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": False,
            },
            "old_agent",
        )
        manager.save_agent(
            {
                "name": "new_agent",
                "agent_class": "BaseAgent",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": False,
            },
            "old_agent",
        )

        assert not (manager.user_agents_dir / "old_agent.yaml").exists()
        assert (manager.user_agents_dir / "new_agent.yaml").exists()
        assert manager.load_agent_config("new_agent")["name"] == "new_agent"
    finally:
        g_config["workspace"] = original_workspace


def test_load_all_agents_prefers_yaml_over_duplicate_yml() -> None:
    workspace_dir = _make_local_tmp_dir("agents_duplicate_ext")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        yaml_path = manager.user_agents_dir / "default.yaml"
        yml_path = manager.user_agents_dir / "default.yml"

        yaml_path.write_text(
            yaml.safe_dump(
                {
                    "name": "default",
                    "agent_class": "LoopAgent",
                    "description": "new",
                    "instruction": "You are helpful.",
                    "memory": True,
                    "max_iterations": 100,
                },
                sort_keys=False,
                allow_unicode=True,
            ),
            encoding="utf-8",
        )
        yml_path.write_text(
            yaml.safe_dump(
                {
                    "name": "default",
                    "agent_class": "LoopAgent",
                    "description": "old",
                    "instruction": "You are helpful.",
                    "memory": True,
                    "max_iterations": 15,
                },
                sort_keys=False,
                allow_unicode=True,
            ),
            encoding="utf-8",
        )

        all_configs = manager.load_all_agents_configs()
        assert all_configs["default"]["max_iterations"] == 100
        assert all_configs["default"]["_config_key"] == "default"

        manager.save_agent(all_configs["default"], "default")
        assert yaml_path.exists()
        assert not yml_path.exists()
    finally:
        g_config["workspace"] = original_workspace


def test_root_agent_settings_api_updates_runtime_fields() -> None:
    workspace_dir = _make_local_tmp_dir("agent_settings_root")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "root_custom",
                "agent_class": "LoopAgent",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": False,
            },
            "root_custom",
        )

        update_resp = asyncio.run(
            update_agent_settings_api(
                UpdateAgentSettingsRequest(
                    user_id="tester",
                    agent_name="root_custom",
                    settings={
                        "max_iterations": 7,
                        "temperature": 0.25,
                        "max_conversation_docs": 4,
                    },
                )
            )
        )
        get_resp = asyncio.run(get_agent_settings_api(user_id="tester", agent_name="root_custom"))
        saved_config = manager.load_agent_config("root_custom")

        assert update_resp.settings["max_iterations"] == 7
        assert get_resp.settings == update_resp.settings
        assert saved_config["max_iterations"] == 7
        assert saved_config["temperature"] == 0.25
        assert saved_config["max_conversation_docs"] == 4
    finally:
        g_config["workspace"] = original_workspace


def test_direct_agent_settings_api_ignores_max_iterations() -> None:
    workspace_dir = _make_local_tmp_dir("agent_settings_direct")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "simple_custom",
                "agent_class": "LLMAgent",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": False,
            },
            "simple_custom",
        )

        update_resp = asyncio.run(
            update_agent_settings_api(
                UpdateAgentSettingsRequest(
                    user_id="tester",
                    agent_name="simple_custom",
                    settings={
                        "max_iterations": 7,
                        "temperature": 0.4,
                        "max_conversation_docs": 2,
                    },
                )
            )
        )
        saved_config = manager.load_agent_config("simple_custom")

        assert "max_iterations" not in update_resp.settings
        assert "max_iterations" not in saved_config
        assert saved_config["temperature"] == 0.4
        assert saved_config["max_conversation_docs"] == 2
    finally:
        g_config["workspace"] = original_workspace


def test_load_agent_can_disable_memory_for_runtime_only(monkeypatch) -> None:
    workspace_dir = _make_local_tmp_dir("agents_runtime_memory")
    original_workspace = dict(g_config.get("workspace", {}) or {})
    g_config["workspace"] = {"base_path": str(workspace_dir)}

    monkeypatch.setattr(
        base_agent_module,
        "resolve_model_configs_for_agent",
        lambda agent_name=None, agent_class=None: {"test-model": {}},
    )
    monkeypatch.setattr(
        base_agent_module,
        "resolve_default_model_name",
        lambda agent_name=None, model_configs=None, agent_class=None: "test-model",
    )
    monkeypatch.setattr(base_agent_module, "get_llm_provider", lambda *args, **kwargs: object())

    def fail_memory_init(user_id="default_user"):
        raise AssertionError("Runtime _disable_memory should prevent memory initialization")

    monkeypatch.setattr(base_agent_module, "get_memory_instance", fail_memory_init)

    try:
        manager = AgentsManager(user_id="tester")
        manager.save_agent(
            {
                "name": "direct_with_memory",
                "agent_class": "LLMAgent",
                "description": "demo",
                "instruction": "You are helpful.",
                "tools": [],
                "memory": True,
            },
            "direct_with_memory",
        )

        agent = manager.load_agent(
            "direct_with_memory",
            user_id="tester",
            session_id="session",
            args={"_disable_memory": True},
        )
        saved_config = manager.load_agent_config("direct_with_memory")

        assert agent is not None
        assert agent.memory is None
        assert saved_config["memory"] is True
        assert "_disable_memory" not in agent.args
    finally:
        g_config["workspace"] = original_workspace


def _make_local_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target
