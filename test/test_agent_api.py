import asyncio
from collections import OrderedDict
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.agent import vm
from src.agent.agents_manager import AgentsManager
from src.agent.catalog import Catalog
from src.agent.tools import workflow_design_tool
from src.agent.vm import mcp_catalog, tool_catalog
from src.api.sys_api import agent_api
from src.api.sys_api.agent_api import ToolsManager
from src.agent.tools import mcp_oauth
from test.test_agent_runtime import runtime
from test.test_api_security import login, server


def test_agent_settings_update_reset_and_reject_invalid_or_cross_account_changes(server, runtime):
    client, _, _, _ = server
    alice, bob = login(client), login(client, "bob")
    manager = AgentsManager("alice")
    manager.save_agent({
        "name": "reviewer", "agent_class": "LoopAgent", "instruction": "Review a report",
        "max_iteration": 7, "api_key": "fixture-agent-key",
    }, "reviewer")
    target = {"user_id": "alice", "agent_name": "reviewer"}
    read_url = "/agent/get_agent_settings"
    write_url = "/agent/update_agent_settings"

    response = client.get(read_url, headers=alice, params=target)
    assert response.status_code == 200
    assert response.json()["settings"] == {
        "reasoning_enabled": True, "temperature": None, "max_conversation_docs": 10, "max_iterations": 7,
    }

    patch = {"max_iterations": "20", "temperature": 0, "max_conversation_docs": 0, "reasoning_enabled": False}
    updated = client.put(write_url, headers=alice, json={**target, "settings": patch})
    assert updated.status_code == 200, updated.text
    settings = updated.json()["settings"]
    assert settings == {**patch, "max_iterations": 20}
    assert updated.json()["agent_config"]["api_key_configured"] is True
    assert "fixture-agent-key" not in updated.text
    assert client.get(read_url, headers=alice, params=target).json()["settings"] == settings

    for changes, error in (
        ({"sandbox_mode": "disabled"}, "unsupported agent setting"),
        ({"reasoning_enabled": "unknown"}, "must be a boolean"),
        ({"max_iterations": "many"}, "must be an integer"),
        ({"max_iterations": 101}, "between 1 and 100"),
        ({"temperature": "high"}, "must be a number"),
        ({"temperature": 2.1}, "between 0.0 and 2.0"),
        ({"max_conversation_docs": -1}, "between 0 and 50"),
    ):
        failure = client.put(write_url, headers=alice, json={**target, "settings": changes})
        assert failure.status_code == 400, changes
        assert error in failure.json()["detail"]["result_message"]
    assert client.put(write_url, headers=bob, json={**target, "settings": patch}).status_code == 403
    assert client.put(write_url, headers=bob, json={**target, "user_id": "bob", "settings": patch}).status_code == 404
    assert client.get(read_url, headers=alice, params=target).json()["settings"] == settings

    cleared = client.put(write_url, headers=alice, json={**target, "settings": {"temperature": None}})
    assert cleared.status_code == 200
    assert cleared.json()["settings"]["temperature"] is None
    assert manager.load_agent_config("reviewer")["api_key"] == "fixture-agent-key"

    deleted = client.request("DELETE", "/agent/delete_agents", headers=alice, json=target)
    assert deleted.status_code == 200, deleted.text
    assert client.get(read_url, headers=alice, params=target).status_code == 404


def test_agent_listing_inlines_legacy_prompt_references_and_keeps_imported_configs_editable(
    server, runtime, monkeypatch,
):
    client, _, _, _ = server
    headers = login(client)
    active = {"name": "legacy", "agent_class": "LLMAgent", "prompt_ref": {"name": "existing"}}
    stale = {"name": "stale", "agent_class": "LLMAgent", "prompt_ref": {"name": "missing"}}
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {"legacy": active, "stale": stale})
    resolve = Mock(side_effect=[{**active, "instruction": "Legacy prompt text"}, ValueError("Prompt not found")])
    monkeypatch.setattr(Catalog, "inline_prompt", resolve)
    monkeypatch.setattr(vm, "required", lambda *_: False)
    result = client.get("/agent/get_agents", headers=headers)
    assert result.status_code == 200
    listed = result.json()["agents"]
    assert listed["legacy"]["instruction"] == "Legacy prompt text"
    assert listed["stale"]["prompt_ref"] == {"name": "missing"}
    assert resolve.call_count == 2


def test_workflow_design_requires_the_configured_designer(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(vm, "required", lambda *_: False)
    monkeypatch.setattr(AgentsManager, "load_agent_config", Mock(return_value=None))
    response = client.post("/agent/generate_workflow", headers=headers, json={"description": "Create weekly report"})
    assert response.status_code == 400
    assert "workflow_designer_agent is not configured" in response.json()["detail"]["result_message"]


def test_agent_config_defaults_and_legacy_settings_reset_keep_only_supported_values():
    loop = {"agent_class": "LoopAgent", "max_iteration": 7, "max_conversation_docs": 12}
    assert agent_api._resolved_agent_settings({"agent_class": "LoopAgent"})["max_iterations"] == 15
    assert agent_api._resolved_agent_settings(loop)["max_conversation_docs"] == 12
    assert agent_api._resolved_agent_settings({"agent_class": "LLMAgent"}) == {
        "reasoning_enabled": False, "temperature": None, "max_conversation_docs": 10,
    }
    patch = agent_api._normalize_agent_settings_patch({"max_iteration": None, "reasoning_enabled": None})
    assert patch == {"max_iterations": None, "reasoning_enabled": None}
    assert agent_api._apply_agent_settings_patch(loop, patch) == {
        "agent_class": "LoopAgent", "max_conversation_docs": 12,
    }
    assert agent_api._apply_agent_settings_patch({"agent_class": "LLMAgent"}, {"max_iterations": 10}) == {
        "agent_class": "LLMAgent",
    }
    with pytest.raises(ValueError, match="must be an object"):
        agent_api._normalize_agent_settings_patch([])


def test_workflow_json_parser_preserves_escaped_characters_and_legacy_embedded_objects():
    payload = 'prefix [{"instruction":"Review \\"item\\"\r\nNext"}] suffix'
    assert agent_api._extract_json_object(payload) == {"instruction": 'Review "item"\r\nNext'}
    assert agent_api._extract_json_object('[{"name":"legacy"}]') == {"name": "legacy"}
    with pytest.raises(ValueError, match="JSON object"):
        agent_api._extract_json_object("[1, 2]")


def test_skill_catalog_reuses_evicts_and_refreshes_user_entries(monkeypatch, tmp_path):
    details = {"summary": {"skill_md": "original instructions"}}
    scan = Mock(return_value=details)
    monkeypatch.setattr(agent_api, "SkillsManager", Mock(return_value=SimpleNamespace(get_skills_details=scan)))
    monkeypatch.setattr(agent_api, "_skill_catalog_cache", OrderedDict())
    monkeypatch.setattr(agent_api, "_skill_catalog_revision", 0)
    monkeypatch.setattr(agent_api, "_SKILL_CATALOG_CACHE_LIMIT", 1)
    monkeypatch.setattr(agent_api, "get_user_skills_path", lambda user: tmp_path / user)
    for _ in range(2):
        assert asyncio.run(agent_api.get_skills_api("alice")).skills == ["summary"]
    scan.assert_called_once()
    asyncio.run(agent_api.get_skills_api("bob"))
    asyncio.run(agent_api.get_skills_api("alice"))
    scan.return_value = {"updated": {"skill_md": "edited instructions"}}
    assert asyncio.run(agent_api.get_skills_api("alice", refresh=True)).skills == ["updated"]
    assert scan.call_count == 4
    agent_api._invalidate_skill_catalog("bob")
    assert asyncio.run(agent_api.get_skills_api("alice")).skills == ["updated"]
    scan.side_effect = OSError("fixture storage failure")
    agent_api._invalidate_skill_catalog("alice")
    with pytest.raises(agent_api.HTTPException) as failed:
        asyncio.run(agent_api.get_skills_api("alice"))
    assert failed.value.status_code == 500


def test_skill_catalog_does_not_cache_an_oversized_manifest(monkeypatch, tmp_path):
    details = {"summary": {"skill_md": "x" * (1024 * 1024 + 1)}}
    scan = Mock(return_value=details)
    manager = Mock(return_value=SimpleNamespace(get_skills_details=scan))
    monkeypatch.setattr(agent_api, "SkillsManager", manager)
    monkeypatch.setattr(agent_api, "_skill_catalog_cache", OrderedDict())
    monkeypatch.setattr(agent_api, "get_user_skills_path", lambda user: tmp_path / user)
    for _ in range(2):
        assert agent_api._read_skill_catalog("alice") == details
    assert scan.call_count == 2


def test_workflow_generation_validates_model_output_before_returning_a_draft(server, runtime, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    monkeypatch.setattr(vm, "required", lambda *_: False)
    monkeypatch.setattr(workflow_design_tool, "workflow_resource_catalog", lambda _: {})
    designer = Mock()
    create = Mock(return_value=designer)
    monkeypatch.setattr(AgentsManager, "create_agent", create)
    generated_config = {
        "name": "review-workflow", "instruction": "Review\nThen\tSummarize",
        "workflow": {"start": "answer", "nodes": {"answer": {"type": "llm"}}},
    }

    def set_output(output):
        designer.generate.return_value = iter([
            SimpleNamespace(chunk_type="intermediate_chunk", data_type="text", content="ignored progress"),
            SimpleNamespace(chunk_type="final_chunk", data_type="text", content=output),
        ])

    request = {"user_id": "alice", "mode": "edit", "description": "Review a report"}
    route = "/agent/generate_workflow"
    for output in (
        json.dumps({"agent_config": generated_config, "summary": "Review workflow"}),
        "```json\n" + json.dumps(generated_config).replace(r"\n", "\n").replace(r"\t", "\t") + "\n```",
    ):
        set_output(output)
        result = client.post(route, headers=headers, json=request)
        assert result.status_code == 200, result.text
        assert result.json()["validation"]["valid"] is True
        assert result.json()["agent_config"]["instruction"] == generated_config["instruction"]
        assert result.json()["agent_config"]["agent_class"] == "WorkflowAgent"
    assert json.loads(designer.generate.call_args.args[0])["mode"] == "edit"
    assert create.call_args.kwargs["user_id"] == "alice"
    assert AgentsManager("alice").load_agent_config("review-workflow") is None

    for output, error in (("", "empty response"), ("no design", "JSON object"),
                          ('{"workflow": {"start": "missing"}}', "at least one node")):
        set_output(output)
        result = client.post(route, headers=headers, json=request)
        assert result.status_code == 400, output
        assert error in result.json()["detail"]["result_message"]
    assert client.post(route, headers=headers, json={**request, "description": " "}).status_code == 400
    designer.generate.side_effect = OSError("fixture provider detail")
    failure = client.post(route, headers=headers, json=request)
    assert failure.status_code == 500
    assert "fixture provider detail" not in failure.text
    monkeypatch.setattr(vm, "required", lambda *_: True)
    assert client.post(route, headers=headers, json=request).status_code == 403


def test_tool_catalog_reports_mcp_tools_and_blocks_unauthorized_discovery(server, monkeypatch):
    client, _, _, _ = server
    alice, bob = login(client), login(client, "bob")
    builtin = SimpleNamespace(name="search", display_name="Search", parameters={"type": "object"})
    external = SimpleNamespace(
        name="notes__fetch", display_name="Notes", parameters=None, mcp_server_name="notes",
        transport="streamable-http", remote_name="fetch", legacy_name="mcp_fetch",
    )
    blank = SimpleNamespace(name="")
    calls = []

    def saved_tools(user_id, *, issues):
        calls.append(user_id)
        issues["offline"] = "unavailable"
        return [external, blank]

    def authorize(user_id):
        if user_id != "alice":
            raise PermissionError("fixture denial")

    monkeypatch.setattr(vm, "required", lambda *_: True)
    monkeypatch.setattr(vm, "authorize", authorize)
    monkeypatch.setattr(tool_catalog, "tools", lambda _: [builtin])
    monkeypatch.setattr(mcp_catalog, "saved_tools", saved_tools)
    route = "/agent/get_tools"
    denial = client.get(route, headers=bob, params={"user_id": "bob"})
    assert denial.status_code == 200
    assert denial.json()["mcp_disabled"] and denial.json()["tools"] == []
    assert calls == []

    dto = client.get(route, headers=alice, params={"user_id": "alice"}).json()
    assert calls == ["alice"]
    assert not dto["mcp_selectable"] and dto["mcp_issues"] == {"offline": "unavailable"}
    assert [item["name"] for item in dto["tools"]] == ["notes__fetch", "search"]
    assert dto["tools"][0]["mcp_service"] == "notes"
    assert dto["tools"][0]["mcp_tool"] == "fetch"
    assert dto["tools"][0]["parameters"] == {"type": "object", "properties": {}}

    monkeypatch.setattr(vm, "required", lambda *_: False)
    manager = SimpleNamespace(tools=[builtin], function_tools=[blank], mcp_tools=[external],
                              mcps_manager=SimpleNamespace(discovery_issues={"stdio": "unavailable"}))
    monkeypatch.setattr(ToolsManager, "get_instance", lambda **_: manager)
    local = client.get(route, headers=alice, params={"user_id": "alice"}).json()
    assert local["mcp_selectable"] and local["mcp_issues"] == {"stdio": "unavailable"}
    assert local["tools"] == dto["tools"]
    assert calls == ["alice"]


def test_mcp_configuration_list_edit_and_refresh_distinguish_invalid_and_unavailable_services(server, monkeypatch):
    client, _, _, _ = server
    admin = login(client, "admin")
    previous = {"mcp_servers": {
        "notes": {"type": "streamable-http", "url": "https://notes.example.test", "headers": {"Authorization": "fixture"}},
        "local": {"type": "stdio", "command": "helper", "args": ["--port", "2222"]},
    }}
    from src.agent.tools import mcps_manager
    monkeypatch.setattr(mcps_manager, "read_account_mcp_config", lambda _: previous)
    listed = client.get("/agent/get_mcps", headers=admin).json()
    assert listed["mcp_configs"]["mcp_servers"]["notes"]["headers_configured"] is True
    assert "fixture" not in json.dumps(listed)
    manager = Mock()
    manager.load_mcp_configs.return_value = previous
    manager.mcps_manager.get_tools.return_value = ["discovered"]
    monkeypatch.setattr(ToolsManager, "get_instance", lambda **_: manager)
    monkeypatch.setattr(mcp_oauth, "profiles", lambda: {"reserved": {}})
    monkeypatch.setattr(vm, "required", lambda *_: False)
    route = "/agent/update_mcp_configs"

    assert client.put(route, headers=admin, json={"mcp_configs": {}, "refresh_only": True}).status_code == 200
    assert manager.mcp_tools == ["discovered"]
    manager.mcps_manager.reload.assert_called_once()
    for config, name, status in (
        (["invalid"], None, 422), ({"reserved": {}}, None, 500),
        ({"notes": {}}, "local", 422), ({"unknown": {}}, "unknown", 404),
        ({"notes": "wrong shape"}, None, 422),
        ({"notes": {"type": "streamable-http", "ssl_verify": "invalid"}}, None, 422),
    ):
        data = {"mcp_configs": {"mcp_servers": config}, "service_name": name}
        assert client.put(route, headers=admin, json=data).status_code == status, config
    manager.update_mcp_config.assert_not_called()

    from test.test_mcp_tls import make_certificate

    pem, _ = make_certificate()
    custom = {"service_name": "notes", "mcp_configs": {"mcp_servers": {
        "notes": {"ssl_verify": "custom", "ca_cert": pem},
    }}}
    assert client.put(route, headers=admin, json=custom).status_code == 200
    saved_notes = manager.update_mcp_config.call_args.args[0]["mcp_servers"]["notes"]
    assert saved_notes["ca_cert"] == pem and saved_notes["ssl_verify"] == "custom"

    # Changing transport must drop the old transport's fields.
    edit = {"service_name": "notes", "mcp_configs": {
        "mcp_servers": {"notes": {"type": "stdio", "command": "helper", "env": {"LANG": "en_US"}}},
    }}
    assert client.put(route, headers=admin, json=edit).status_code == 200
    saved = manager.update_mcp_config.call_args.args[0]["mcp_servers"]
    assert saved["local"] == previous["mcp_servers"]["local"]
    assert saved["notes"]["env"] == {"LANG": "en_US"}
    assert "url" not in saved["notes"] and "headers" not in saved["notes"]

    monkeypatch.setattr(vm, "required", lambda *_: True)
    refresh = Mock(side_effect=OSError("fixture controller unavailable"))
    monkeypatch.setattr(mcp_catalog, "refresh", refresh)
    assert client.put(route, headers=admin, json=edit).json()["result_message"] == "MCP discovery unavailable"
    refresh.assert_called_once_with("admin", {"notes"})
    monkeypatch.setattr(mcps_manager, "read_account_mcp_config", Mock(side_effect=OSError("private source")))
    failed = client.get("/agent/get_mcps", headers=admin)
    assert failed.status_code == 500 and "private source" not in failed.text


def test_agent_and_skill_mutation_storage_errors_and_missing_items(server, runtime, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    agent_config = {"name": "draft", "instruction": "Review", "agent_class": "LLMAgent"}
    for method, route in (("POST", "create_agents"), ("PUT", "update_agents")):
        for dependency_error, code in ((PermissionError("read only"), 403), (ValueError("invalid config"), 400),
                                       (OSError("private path"), 500)):
            save = Mock(side_effect=dependency_error)
            monkeypatch.setattr(AgentsManager, "save_agent", save)
            response = client.request(method, f"/agent/{route}", headers=headers,
                                      json={"agent_name": "draft", "agent_config": agent_config})
            assert response.status_code == code
            save.assert_called_once()

    for error, code in ((None, 500), (PermissionError("read only"), 403), (OSError("private path"), 500)):
        delete = Mock(return_value=False, side_effect=error)
        monkeypatch.setattr(ToolsManager, "get_instance", lambda **_: SimpleNamespace(delete_skill=delete))
        response = client.request("DELETE", "/agent/delete_skills", headers=headers, json={"skill_dir": "missing"})
        # A missing skill is a client error and storage failure is a server error.
        assert response.status_code == (400 if error is None else code)
        delete.assert_called_once_with("missing")

    load = Mock(side_effect=OSError("private path"))
    monkeypatch.setattr(AgentsManager, "load_agent_config", load)
    assert client.get("/agent/get_agent_settings", headers=headers, params={"agent_name": "draft"}).status_code == 500
    assert client.put("/agent/update_agent_settings", headers=headers, json={"agent_name": "draft", "settings": {}}).status_code == 500
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", load)
    assert client.get("/agent/get_agents", headers=headers).status_code == 500
    monkeypatch.setattr(vm, "required", lambda *_: False)
    monkeypatch.setattr(ToolsManager, "get_instance", load)
    assert client.get("/agent/get_tools", headers=headers).status_code == 500
