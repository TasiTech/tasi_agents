import logging
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.api.sys_api import mcp_oauth_api as api
from test.test_api_security import login, server


def test_connection_status_reports_discovery_per_service(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    saved = {
        "ready": {"url": "https://mcp.example.test/ready", "label": "Ready MCP"},
        "waiting": {"url": "https://mcp.example.test/waiting"},
        "blocked": {"url": "https://mcp.example.test/blocked"},
        "legacy": None,
    }
    builtin = next(iter(api.mcp_oauth.KLING_PROFILES))
    monkeypatch.setattr(api.mcp_oauth, "saved_services", lambda user: saved)
    monkeypatch.setattr(api.mcp_oauth, "profiles", lambda: {builtin: api.mcp_oauth.KLING_PROFILES[builtin]})
    monkeypatch.setattr(api.mcp_oauth, "grants", lambda user: dict.fromkeys(("ready", "waiting", "blocked"), "fixture"))
    monkeypatch.setattr(api.vm, "required", lambda user: True)
    monkeypatch.setattr(api.mcp_oauth, "cipher", Mock())

    def profile(name, user):
        if name == "legacy":
            raise api.mcp_oauth.OAuthError("No saved configuration")
        return saved[name]

    def tools(user, *, issues):
        assert user == "alice"
        issues["blocked"] = "network"
        return [SimpleNamespace(mcp_server_name="ready", remote_name="summarize")]

    monkeypatch.setattr(api.mcp_oauth, "profile", profile)
    monkeypatch.setattr(api.mcp_catalog, "saved_tools", tools)
    response = client.get("/agent/oauth", headers=headers)
    assert response.status_code == 200
    rows = {row["name"]: row for row in response.json()["connections"]}
    assert rows.keys() == saved.keys()
    assert rows["ready"] == {
        "name": "ready", "label": "Ready MCP", "url": saved["ready"]["url"],
        "configured": True, "connected": True, "tools": ["summarize"],
        "discovery_required": True, "issue": "",
    }
    assert rows["waiting"]["issue"] == "sandbox"
    assert rows["blocked"]["issue"] == "network"
    assert rows["legacy"]["url"] == "" and rows["legacy"]["configured"] is False


def test_oauth_actions_report_unavailable_services_and_keep_completed_grants(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    root = "/agent/oauth"
    begin = Mock(side_effect=[KeyError("missing"), api.mcp_oauth.OAuthError("Invalid provider settings")])
    monkeypatch.setattr(api.mcp_oauth, "begin", begin)
    assert client.post(root + "/missing/start", headers=headers).status_code == 404
    assert client.post(root + "/notes/start", headers=headers).json() == {"detail": "Invalid provider settings"}
    monkeypatch.setattr(api.mcp_oauth, "disconnect", Mock(side_effect=KeyError("missing")))
    assert client.delete(root + "/missing", headers=headers).status_code == 404
    monkeypatch.setattr(api.mcp_oauth, "complete", Mock(return_value="notes"))
    monkeypatch.setattr(api.mcp_oauth, "grants", lambda user: {"notes": "fixture"})
    refresh = Mock(side_effect=OSError("private execution details"))
    monkeypatch.setattr(api.mcp_catalog, "refresh", refresh)

    callback = {"state": "test-state", "code": "test-code"}
    monkeypatch.setattr(api.vm, "required", lambda user: False)
    assert client.post(root + "/callback", headers=headers, json=callback).json() == {"connected": True}
    refresh.assert_not_called()
    monkeypatch.setattr(api.vm, "required", lambda user: True)
    assert client.post(root + "/callback", headers=headers, json=callback).json() == {"connected": True}
    refresh.assert_called_once_with("alice", {"notes"})
    unavailable = client.post(root + "/notes/discover", headers=headers)
    assert unavailable.status_code == 503 and "private execution details" not in unavailable.text
    refresh.side_effect = None
    assert client.post(root + "/notes/discover", headers=headers).json() == {"checked": True}


@pytest.mark.parametrize(("args", "expected"), [
    (("client", "GET", "/agent/oauth/callback?code=sample&state=sample"), ("client", "GET", "/agent/oauth/callback")),
    (("client", "GET", "/agent/oauth?name=notes"), ("client", "GET", "/agent/oauth?name=notes")),
    (("client", "GET", None), ("client", "GET", None)),
    (("client",), ("client",)),
])
def test_access_log_filter_preserves_requests_without_oauth_callback_credentials(args, expected):
    record = logging.LogRecord("uvicorn.access", logging.INFO, "", 0, "request", args, None)
    assert api.OAuthCallbackLogFilter().filter(record)
    assert record.args == expected
