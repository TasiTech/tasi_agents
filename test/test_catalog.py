import json
import pytest

from src.agent.catalog import Catalog, resolve_prompt
from src.agent.agents_manager import AgentsManager
from src.agent.runtime.store import RunConflict, encoded, fingerprint
from test.test_agent_runtime import runtime


def config(instruction="one"):
    return {"name": "demo", "agent_class": "LLMAgent", "description": "demo", "instruction": instruction, "memory": False, "tools": []}


def test_save_draft_publish_and_rollback_preserve_current_credentials(runtime):
    manager = AgentsManager(user_id="alice")
    manager.save_agent({**config(), "api_key": "old-key", "headers": {"Authorization": "old-secret"}, "args": {"deferred_tools": False, "custom_api_key": "old-nested"}}, "demo")
    catalog = Catalog()
    assert catalog.history("alice", "agent", "demo")["production"] == 1
    draft = catalog.save("alice", "agent", "demo", {**config("draft"), "args": {"deferred_tools": True}})
    assert manager.load_agent_config("demo")["instruction"] == "one"
    catalog.publish_agent(manager, "demo", draft, expected=1)
    assert manager.load_agent_config("demo")["instruction"] == "draft"
    assert manager.load_agent_config("demo")["api_key"] == "old-key"
    assert manager.load_agent_config("demo")["args"]["custom_api_key"] == "old-nested"
    manager.save_agent({"name": "demo", "api_key": "new-key", "headers": {"Authorization": "new-secret"}}, "demo")
    catalog.publish_agent(manager, "demo", 1, expected=draft)
    restored = manager.load_agent_config("demo")
    assert restored["instruction"] == "one" and restored["api_key"] == "new-key"
    assert restored["headers"]["Authorization"] == "new-secret"
    assert restored["args"]["deferred_tools"] is False
    with catalog.connect() as db:
        saved = "".join(row[0] for row in db.execute("SELECT payload FROM revisions"))
    assert not any(secret in saved for secret in ("old-key", "new-key", "old-secret", "new-secret", "old-nested"))


def test_agent_publish_rejects_stale_editor_and_reconciles_yaml_edits(runtime):
    manager = AgentsManager(user_id="alice")
    manager.save_agent(config(), "demo")
    catalog = Catalog()
    draft = catalog.save("alice", "agent", "demo", config("draft"))
    manager.save_agent(config("other editor"), "demo")
    with pytest.raises(RunConflict):
        catalog.publish_agent(manager, "demo", draft, expected=1)
    assert manager.load_agent_config("demo")["instruction"] == "other editor"


def test_legacy_agent_versions_ignore_sandbox_without_renumbering(runtime):
    manager = AgentsManager("alice")
    catalog = Catalog()
    clean = {**config(), "args": {"temperature": 0.4}}
    with catalog.connect() as db:
        db.execute("INSERT INTO resources VALUES('alice','agent','demo',2)")
        for version, mode in enumerate(("native", "disabled"), start=1):
            legacy = {**clean, "sandbox_mode": mode, "args": {**clean["args"], "sandbox_workspace_scope": "user"}}
            db.execute("INSERT INTO revisions VALUES('alice','agent','demo',?,?,?,0)",
                       (version, encoded(legacy), fingerprint(legacy)))
    path = manager.user_agents_dir / "demo.yaml"
    path.write_text(json.dumps(legacy), encoding="utf-8")
    assert manager.load_agent_config("demo") == clean
    assert manager.load_all_agents_configs()["demo"] == {**clean, "_config_key": "demo"}
    catalog.sync_agent(manager, "demo")
    assert catalog.history("alice", "agent", "demo")["production"] == 2
    assert catalog.get("alice", "agent", "demo", 1)["payload"] == clean
    catalog.publish_agent(manager, "demo", 1, expected=2)
    assert "sandbox_" not in path.read_text(encoding="utf-8")
    manager.save_agent(legacy, "demo")
    catalog.sync_agent(manager, "demo")
    history = catalog.history("alice", "agent", "demo")
    assert history["production"] == 1
    assert [row["version"] for row in history["versions"]] == [2, 1]


def test_team_share_and_import_drop_legacy_agent_sandbox(runtime, monkeypatch, tmp_path):
    from src.common import teams
    from src.common.data_base import SQLiteClient

    db = SQLiteClient(str(tmp_path / "teams.db"))
    monkeypatch.setattr(teams, "backend", lambda: db)
    team = teams.create("alice", "Ops")["id"]
    db.hset(teams.key(team, ":members"), "bob", True)
    legacy = {**config(), "sandbox_mode": "docker", "args": {"temperature": 0.3, "sandbox_workspace_scope": "user"}}
    path = AgentsManager("alice").user_agents_dir / "demo.yaml"
    path.write_text(json.dumps(legacy), encoding="utf-8")
    item = teams.share(team, "alice", "agent", "demo")
    key = teams.key(team, ":asset:" + item)
    clean = {**config(), "args": {"temperature": 0.3}}
    assert db.get(key) == clean
    db.set(key, legacy)  # An existing share created before the global policy.
    name = teams.copy_resource(team, item, "bob")
    assert AgentsManager("bob").load_agent_config(name) == {**clean, "name": name}


def test_prompt_versions_follow_production_or_pin_and_are_user_scoped(runtime):
    catalog = Catalog()
    one = catalog.save("alice", "prompt", "shared", {"text": "Hello {{user_id}} {{topic}} {{current_date}}"})
    with pytest.raises(KeyError):
        resolve_prompt("alice", {"name": "shared"})
    catalog.publish_prompt("alice", "shared", one)
    assert "Hello alice reports" in resolve_prompt("alice", {"name": "shared"}, {"topic": "reports", "user_id": "forged"})
    two = catalog.save("alice", "prompt", "shared", {"text": "updated"})
    assert resolve_prompt("alice", {"name": "shared"}).startswith("Hello")
    catalog.publish_prompt("alice", "shared", two)
    assert resolve_prompt("alice", {"name": "shared"}) == "updated"
    assert resolve_prompt("alice", {"name": "shared", "version": one}).startswith("Hello")
    with pytest.raises(KeyError):
        resolve_prompt("bob", {"name": "shared"})
    assert catalog.prompts("bob") == []


def test_missing_linked_prompt_cannot_be_published(runtime):
    manager = AgentsManager(user_id="alice")
    manager.save_agent(config(), "demo")
    with pytest.raises(ValueError, match="missing"):
        manager.save_agent({**config("bad"), "prompt_ref": {"name": "missing"}}, "demo")
    assert manager.load_agent_config("demo")["instruction"] == "one"


def test_prompt_publish_rejects_stale_editor(runtime):
    catalog = Catalog()
    one = catalog.save("alice", "prompt", "example", {"text": "one"})
    two = catalog.save("alice", "prompt", "example", {"text": "two"})
    catalog.publish_prompt("alice", "example", one, expected=0)
    with pytest.raises(RunConflict):
        catalog.publish_prompt("alice", "example", two, expected=0)
    assert resolve_prompt("alice", {"name": "example"}) == "one"


def test_agent_initialization_resolves_prompt_and_explicit_unlink(runtime, monkeypatch):
    from src.agent import base_agent
    catalog = Catalog()
    version = catalog.save("alice", "prompt", "example", {"text": "{{user_id}} handles {{topic}}"})
    catalog.publish_prompt("alice", "example", version)
    monkeypatch.setattr(base_agent, "resolve_model_configs_for_agent", lambda *a, **kw: {"mock": {}})
    monkeypatch.setattr(base_agent, "resolve_default_model_name", lambda *a, **kw: "mock")
    monkeypatch.setattr(base_agent, "get_llm_provider", lambda *a, **kw: object())
    value = {**config(), "prompt_ref": {"name": "example"}, "args": {"prompt_variables": {"topic": "reports"}, "_agent_run_id": "forged"}}
    overrides = {"sandbox_mode": "native", "_sandbox_mode": "disabled", "sandbox_workspace_scope": "user"}
    value.update(overrides)
    value["args"].update(overrides)
    agent = AgentsManager.create_agent(value, "alice", "chat", overrides)
    assert agent.instruction == "alice handles reports"
    assert "_agent_run_id" not in agent.args
    assert not hasattr(agent, "_sandbox_mode") and not overrides.keys() & agent.args.keys()
    assert value["sandbox_mode"] == "native" and value["args"]["sandbox_workspace_scope"] == "user"
    value["args"]["prompt_ref"] = {"name": "example"}
    value["prompt_ref"] = None
    assert AgentsManager.create_agent(value, "alice", "chat", {}).instruction == "one"
    delegated = base_agent.delegated_agent_args({"prompt_ref": {"name": "example"}, "prompt_variables": {"topic": "parent"}, "_agent_run_id": "root-run"})
    child = AgentsManager.create_agent(config("child instruction"), "alice", "chat_child", delegated)
    assert child.instruction == "child instruction" and child.args["_agent_run_id"] == "root-run"
