from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.agent.agents_manager import AgentsManager
from src.agent.catalog import Catalog
from src.api.sys_api import catalog_api
from test.test_agent_runtime import runtime
from test.test_api_security import server, login
from test.test_catalog import config


def test_agent_drafts_are_private_and_publish_is_guarded(server, runtime):
    client, _, _, _ = server
    alice, bob, admin = (login(client, user) for user in ("alice", "bob", "admin"))
    manager = AgentsManager(user_id="alice")
    manager.save_agent({**config(), "api_key": "private-current-key", "args": {"deferred_tools": False, "access_token": "private-nested-key"}}, "demo")
    path = "/agent/revisions/agent/demo"
    assert client.get(path, headers=alice).json()["production"] == 1
    invalid = client.post("/agent/revisions/agent/incomplete", headers=alice, json={"payload": {"instruction": "draft"}})
    assert invalid.status_code == 400
    response = client.post(path, headers=alice, json={"payload": {"instruction": "draft", "args": {}, "args_configured": True}})
    assert response.status_code == 200, response.text
    version = response.json()["version"]
    assert manager.load_agent_config("demo")["instruction"] == "one"
    snapshot = client.get(f"{path}/{version}", headers=alice)
    assert snapshot.status_code == 200 and "private-" not in snapshot.text
    assert snapshot.json()["payload"]["args"]["deferred_tools"] is False
    assert client.get(f"{path}/{version}", headers=bob).status_code == 404
    for headers in (bob, admin):
        assert client.get(f"{path}?user_id=alice", headers=headers).status_code == 403
        assert client.post(f"{path}/publish", headers=headers, json={"user_id": "alice", "version": version}).status_code == 403
    assert client.post(f"{path}/publish", headers=alice, json={"version": version, "expected_production": 0}).status_code == 409
    response = client.post(f"{path}/publish", headers=alice, json={"version": version, "expected_production": 1})
    assert response.status_code == 200, response.text
    assert manager.load_agent_config("demo")["instruction"] == "draft"
    assert manager.load_agent_config("demo")["api_key"] == "private-current-key"
    assert client.post(f"{path}/rollback", headers=alice, json={"version": version, "expected_production": version}).status_code == 400
    assert client.post(f"{path}/rollback", headers=alice, json={"version": 1, "expected_production": version}).status_code == 200
    assert manager.load_agent_config("demo")["instruction"] == "one"
    assert client.get(path, headers=alice).json()["production"] == 1


def test_prompt_library_owner_linking_and_new_agent_publish(server, runtime):
    client, _, _, _ = server
    alice, bob = login(client, "alice"), login(client, "bob")
    path = "/agent/revisions/prompt/reports"
    assert client.post(path, headers=alice, json={"payload": {"text": "new standalone prompt"}}).status_code == 410
    catalog = Catalog()
    version = catalog.save("alice", "prompt", "reports", {"text": "Report for {{user_id}}"})
    assert client.get("/agent/prompts", headers=bob).json()["prompts"] == []
    assert client.get("/agent/prompts", headers=alice).json()["prompts"] == [{"name": "reports", "production": None}]
    agent_path = "/agent/revisions/agent/new-agent"
    payload = {"payload": {**config(), "prompt_ref": {"name": "reports"}}}
    assert client.post(agent_path, headers=alice, json=payload).status_code == 400
    assert client.post(f"{path}/publish", headers=alice, json={"version": version, "expected_production": 0}).status_code == 410
    catalog.publish_prompt("alice", "reports", version)
    draft = client.post(agent_path, headers=alice, json=payload)
    assert draft.status_code == 200, draft.text
    second = catalog.save("alice", "prompt", "reports", {"text": "Different text"})
    catalog.publish_prompt("alice", "reports", second)
    publish = {"version": draft.json()["version"], "expected_production": 0}
    response = client.post(f"{agent_path}/publish", headers=alice, json=publish)
    assert response.status_code == 200, response.text
    agent = AgentsManager(user_id="alice").load_agent_config("new-agent")
    assert agent["instruction"] == "Report for {{user_id}}" and agent["render_prompt_template"] is True
    assert "prompt_ref" not in agent
    assert client.get("/agent/revisions/other/example", headers=alice).status_code == 400
    assert client.post("/agent/revisions/other/example", headers=alice, json={"payload": {}}).status_code == 400
    assert client.post("/agent/revisions/other/example/publish", headers=alice, json={"version": 1}).status_code == 400
    assert client.post("/agent/revisions/agent/bad:name", headers=alice, json={"payload": config()}).status_code == 400


def test_catalog_requires_identity_and_handles_storage_permission_denial(server, runtime, monkeypatch):
    client, _, _, _ = server
    with pytest.raises(HTTPException) as denied:
        catalog_api.owner()
    assert denied.value.status_code == 401
    monkeypatch.setattr(Catalog, "get", Mock(side_effect=PermissionError("Revision access denied")))
    response = client.get("/agent/revisions/agent/demo/1", headers=login(client))
    assert response.status_code == 403 and response.json()["detail"] == "Revision access denied"


@pytest.mark.parametrize("user", ["alice", "admin"])
def test_agent_settings_cannot_override_global_sandbox(server, runtime, user):
    client, _, _, _ = server
    headers = login(client, user)
    assert client.get("/agent/sandbox_modes", headers=headers).status_code == 404
    manager = AgentsManager(user)
    overrides = {"sandbox_mode": "disabled", "_sandbox_mode": "native", "sandbox_workspace_scope": "user"}
    value = {**config(), **overrides, "args": {**overrides, "temperature": 0.5}}

    for method, operation in (("POST", "create"), ("PUT", "update")):
        value["instruction"] = operation
        response = client.request(method, f"/agent/{operation}_agents", headers=headers,
                                  json={"user_id": user, "agent_name": "demo", "agent_config": value})
        assert response.status_code == 200, response.text
        saved = manager.load_agent_config("demo")
        assert saved["instruction"] == operation and not overrides.keys() & saved.keys()
        assert saved["args"] == {"temperature": 0.5}
        assert "sandbox_" not in (manager.user_agents_dir / "demo.yaml").read_text(encoding="utf-8")
    listed = client.get("/agent/get_agents", headers=headers, params={"user_id": user}).json()["agents"]["demo"]
    assert not overrides.keys() & listed.keys() and listed["args"] == {}  # Listing redacts args.

    path = "/agent/revisions/agent/demo"
    current = client.get(path, headers=headers).json()["production"]
    value["instruction"] = "draft"
    created = client.post(path, headers=headers, json={"payload": value})
    assert created.status_code == 200, created.text
    version = created.json()["version"]
    draft = client.get(f"{path}/{version}", headers=headers).json()["payload"]
    assert not overrides.keys() & draft.keys() and draft["args"] == {"temperature": 0.5}
    publish = {"version": version, "expected_production": current}
    assert client.post(f"{path}/publish", headers=headers, json=publish).status_code == 200
    assert manager.load_agent_config("demo") == draft
