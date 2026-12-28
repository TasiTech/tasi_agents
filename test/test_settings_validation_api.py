import asyncio
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.agent.cron.service import CronServiceRegistry
from src.api.settings_security import clear_secrets, redact_config
from src.api.sys_api import llm_api, settings_api
from test.test_api_security import login, server


def test_service_settings_validate_and_preserve_the_last_saved_configuration(server, monkeypatch):
    client, _, _, config = server
    headers = login(client, "admin")
    refresh_schedules = Mock()
    monkeypatch.setattr(CronServiceRegistry, "apply_settings", refresh_schedules)
    route = "/settings/update"
    patch = {
        "access": {"session_seconds": 1800, "secure_cookies": True, "allow_registration": False,
                   "allowed_origins": ["", "https://client.example.test:443"]},
        "cron": {"timezone": "UTC", "poll_interval_seconds": 2},
        "office_preview": {"viewer_url": "https://docs.example.test", "storage_url": "http://api.example.test",
                           "jwt_secret": "fixture-secret-" + "x" * 24},
        "knowledge_base": {"internal_api_port": 10706},
        "embedding": {"params": {"batch_size": 2}, "extra_params": {"input_type": "query"}},
    }
    result = client.put(route, headers=headers, json={"settings": patch})
    assert result.status_code == 200, result.text
    assert config["embedding"]["params"] == {"batch_size": 2, "input_type": "query"}
    assert config["cron"] == patch["cron"]
    assert patch["office_preview"]["jwt_secret"] not in result.text
    refresh_schedules.assert_called_once_with(patch["cron"])
    assert client.put(route, headers=headers,
                      json={"settings": {"access": {"allowed_origins": "https://app.example.test,\n"}}}).status_code == 200
    before = {key: value.copy() for key, value in config.items() if isinstance(value, dict)}
    for invalid in (
        {"access": {"session_seconds": 299}}, {"access": {"secure_cookies": "true"}},
        {"access": {"allowed_origins": "https://client.example.test/path"}},
        {"cron": {"timezone": "Unknown/Zone"}}, {"cron": {"poll_interval_seconds": 0}},
        {"office_preview": {"viewer_url": "invalid"}}, {"office_preview": {"jwt_secret": "too short"}},
        {"knowledge_base": {"internal_api_port": 65536}},
        {"embedding": {"extra_params": "invalid"}}, {"embedding": {"extra_params": {"batch_size": 12}}},
        {"startup": "invalid"},
    ):
        failure = client.put(route, headers=headers, json={"settings": invalid})
        assert failure.status_code == 400, (invalid, failure.text)
        assert all(config[key] == value for key, value in before.items())
    refresh_schedules.assert_called_once()


def test_settings_keep_database_changes_pending_and_enforce_explicit_secret_clearing(server, monkeypatch):
    client, _, _, config = server
    admin, alice = login(client, "admin"), login(client)
    pending = {"sqlite": {"db_path": "test.db"}}
    apply = Mock()
    monkeypatch.setattr(settings_api, "save_profile", apply)
    route = "/settings/update"
    assert client.put(route, headers=admin, json={"settings": {"database": pending}}).status_code == 200
    apply.assert_called_once_with({"database": pending})
    monkeypatch.setattr(settings_api, "read_profile", lambda: {"database": pending})
    assert client.get("/settings/get", headers=admin).json()["settings"]["database"] == pending
    assert client.put(route, headers=admin, json={"settings": {"database": pending}}).status_code == 200
    apply.assert_called_once()
    apply.side_effect = ValueError("private bootstrap path")
    failed = client.put(route, headers=admin, json={"settings": {"database": {"type": "redis"}}})
    assert failed.status_code == 400 and "private bootstrap path" not in failed.text

    personal = {"channels": {"email": {"password": "alice-email-secret"}}}
    assert client.put(route, headers=alice, json={"settings": personal}).status_code == 200
    assert client.put(route, headers=alice, json={"settings": {}, "clear_secrets": [["llms", "model", "api_key"]]}).status_code == 403
    assert client.put(route, headers=admin, json={"settings": {}, "clear_secrets": [[]]}).status_code == 400
    missing = client.put(route, headers=admin, json={
        "settings": {}, "clear_secrets": [["missing_provider", "api_key"]],
    })
    assert missing.status_code == 400 and missing.json()["detail"] == "Invalid credential path"
    cleared = client.put(route, headers=alice, json={"settings": {}, "clear_secrets": [["channels", "email", "password"]]})
    assert cleared.status_code == 200
    assert settings_api.read_user_settings("alice")["channels"]["email"]["password"] == ""
    assert config["channels"]["email"]["password"] == "global-mail-secret"


def test_settings_load_legacy_files_or_use_empty_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(settings_api, "_get_settings_db_client", lambda: Mock(get=Mock(side_effect=OSError())))
    assert settings_api.sanitize_settings(None) == {}
    monkeypatch.setattr(settings_api, "get_user_workspace_root", lambda *a, **kw: None)
    assert settings_api.read_user_settings("alice") == {}
    monkeypatch.setattr(settings_api, "get_user_workspace_root", lambda *a, **kw: tmp_path)
    path = tmp_path / "config.yaml"
    path.write_text("theme: {mode: light}\nunknown_field: true", encoding="utf-8")
    assert settings_api.read_user_settings("alice") == {"theme": {"mode": "light"}}
    path.write_text("- invalid settings shape", encoding="utf-8")
    assert settings_api.read_user_settings("alice") == {}


def test_global_preferences_can_be_written_by_the_in_process_settings_caller(monkeypatch):
    config = {"theme": {"mode": "light"}}
    write = Mock()
    monkeypatch.setattr(settings_api, "read_local_config", lambda: config)
    monkeypatch.setattr(settings_api, "write_runtime_config", write)
    assert settings_api._get_settings_db_client() is not None
    saved = asyncio.run(settings_api.update_settings_api(settings_api.UpdateSettingsRequest(
        settings={"theme": {"mode": "dark"}},
    )))
    assert saved.settings["theme"] == {"mode": "dark"}
    write.assert_called_once_with({"theme": {"mode": "dark"}})


def test_settings_read_failures_hide_storage_errors_for_brand_and_configuration(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    monkeypatch.setattr(settings_api, "read_local_config", Mock(side_effect=OSError("private settings path")))
    for path, status in (("/settings/brand", 503), ("/settings/get", 500)):
        result = client.get(path, headers=headers)
        assert result.status_code == status and "private settings path" not in result.text
    with pytest.raises(HTTPException) as failure:
        asyncio.run(settings_api.get_settings_api("admin"))
    assert failure.value.status_code == 500


def test_redaction_and_explicit_clear_preserve_provider_credential_types():
    credentials = {
        "endpoint": "https://[invalid",
        "headers": {"Authorization": "fixture"},
        "args": ["--token", "fixture"],
        "password": "fixture",
        "model": {"max_tokens": 1024},
    }
    assert redact_config(credentials) == {
        "endpoint": "", "endpoint_configured": True,
        "headers": {}, "headers_configured": True,
        "args": [], "args_configured": True,
        "password": "", "password_configured": True,
        "model": {"max_tokens": 1024},
    }
    for path in (["model", "max_tokens"], ["missing", "token"], ["password", "token"]):
        with pytest.raises(HTTPException) as invalid:
            clear_secrets(credentials, [path])
        assert invalid.value.status_code == 400
    clear_secrets(credentials, [["headers"], ["args"], ["password"]])
    assert credentials["headers"] == {} and credentials["args"] == [] and credentials["password"] == ""


def test_model_configuration_storage_failure_does_not_report_success(server, monkeypatch):
    client, _, _, _ = server
    admin = login(client, "admin")
    config = {"llms": {"existing": {"vendor": "openai"}}}
    monkeypatch.setattr(llm_api, "read_local_config", lambda: config.copy())
    save = Mock(side_effect=OSError("private configuration path"))
    monkeypatch.setattr(llm_api, "write_runtime_config", save)
    response = client.put("/llm/update_llm_configs", headers=admin, json={"llms": {"new": {"vendor": "openai"}}})
    assert response.status_code == 500 and "private configuration path" not in response.text
    assert set(config["llms"]) == {"existing"}
    save.assert_called_once()
