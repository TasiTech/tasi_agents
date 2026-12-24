"""Administrator sandbox configuration with an isolated platform database."""
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import MagicMock

import pytest

from src.agent import vm
from src.agent.vm import settings, wire
from src.agent.vm.client import RemoteApp
from src.common.data_base import RedisClient, SQLiteClient
from test.test_agent_runtime import request
from test.test_api_security import login, server


@pytest.fixture
def platform(server, tmp_path, monkeypatch):
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    for name in ("HOST", "PORT", "USERS", "CA", "CERT", "KEY"):
        monkeypatch.delenv("TASI_VM_" + name, raising=False)
    db = SQLiteClient(str(tmp_path / "platform.db"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    return server[0], db


def test_edit_without_tls_runtime_and_restore(platform, monkeypatch):
    client, db = platform
    headers = login(client, "admin")
    def status():
        response = client.get("/sandbox/status", headers=headers)
        assert response.status_code == 200, response.text
        return response.json()

    initial = status()["vm_settings"]
    assert initial == {"source": "deployment", "host": "", "port": 9743, "users": [],
                       "tls": {"ca": False, "cert": False, "key": False}, "revision": settings.current().revision}
    payload = {"host": " NODE.example ", "port": 18743, "users": ["alice", "alice"],
               "revision": initial["revision"]}
    saved = client.put("/sandbox/vm/settings", json=payload, headers=headers)
    assert saved.status_code == 200, saved.text
    assert saved.json() == status()
    assert saved.json()["vm_required"] and not saved.json()["vm_configured"]
    assert saved.json()["vm_users_enabled"]
    assert db.get(settings.KEY)["node"] == {"host": "node.example", "port": 18743, "users": ["alice"]}
    assert saved.json()["vm_settings"]["source"] == "admin"
    revision = saved.json()["vm_settings"]["revision"]
    assert client.put("/sandbox/vm/settings", json=payload, headers=headers).status_code == 409
    assert client.post("/sandbox/vm/test", json=payload, headers=headers).status_code == 409
    assert client.delete("/sandbox/vm/settings", params={"revision": initial["revision"]},
                         headers=headers).status_code == 409
    assert client.post("/sandbox/vm/test", json=dict(payload, revision=revision), headers=headers).status_code == 503
    monkeypatch.setenv("TASI_VM_HOST", "default.example")
    monkeypatch.setenv("TASI_VM_USERS", "*")
    vm.authorize("alice")
    with pytest.raises(PermissionError):
        vm.authorize("bob")
    monkeypatch.setattr(wire, "_dial", lambda host, port: (host, port))
    assert wire.connect() == ("node.example", 18743)
    off = client.put("/sandbox/vm/settings", json={"revision": revision, "host": "", "port": 9743,
                                                   "users": []}, headers=headers)
    assert not off.json()["vm_users_enabled"] and not vm.allowed_users()
    reset = client.delete("/sandbox/vm/settings", params={"revision": off.json()["vm_settings"]["revision"]},
                          headers=headers)
    assert reset.json()["vm_settings"]["source"] == "deployment"
    assert db.get(settings.KEY) is None and wire.connect() == ("default.example", 9743)
    vm.authorize("bob")


def test_vm_settings_restricted_to_vm_mode_and_admin(platform, monkeypatch):
    client, db = platform
    body = {"revision": settings.current().revision, "host": "node.example", "port": 9743, "users": ["alice"]}
    monkeypatch.setattr(wire, "probe", lambda *args: pytest.fail("must not connect"))
    for name, denied in (("alice", 403), ("admin", 409)):
        if name == "admin":
            monkeypatch.setenv("TASI_REQUIRE_VM", "false")
            monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
        headers = login(client, name)
        if name == "alice":
            assert client.get("/sandbox/status", headers=headers).status_code == denied
        assert client.put("/sandbox/vm/settings", json=body, headers=headers).status_code == denied
        assert client.post("/sandbox/vm/test", json=body, headers=headers).status_code == denied
        assert client.delete("/sandbox/vm/settings", params={"revision": body["revision"]},
                             headers=headers).status_code == denied
    assert db.get(settings.KEY) is None


def test_validation_and_sanitized_probe(platform, tmp_path, monkeypatch):
    client, db = platform
    headers = login(client, "admin")
    for field in ("CA", "CERT", "KEY"):
        path = tmp_path / ("private-path-" + field)
        path.write_text("test-file-content")
        monkeypatch.setenv("TASI_VM_" + field, str(path))
    status = client.get("/sandbox/status", headers=headers)
    assert all(status.json()["vm_settings"]["tls"].values())
    assert "private-path" not in status.text and "test-file-content" not in status.text
    body = {"host": "node.example", "port": 9743, "users": ["alice"], "revision": settings.current().revision}
    for changes in ({"host": "https://node.example/"}, {"host": "node.example:443"}, {"host": "0.0.0.0"},
                    {"host": ""}, {"port": 0}, {"port": True}, {"port": 65536}, {"users": ["*", "alice"]},
                    {"users": ["*", "*"]}, {"users": ["a,b"]}, {"key": "file"}, {"mode": "disabled"},
                    {"revision": ""}):
        response = client.put("/sandbox/vm/settings", json={**body, **changes}, headers=headers)
        assert response.status_code in (400, 422), response.text
    def unavailable(host, port):
        raise OSError("private-path-KEY")
    monkeypatch.setattr(wire, "probe", unavailable)
    result = client.post("/sandbox/vm/test", headers=headers, json=body)
    assert result.status_code == 503 and "private-path" not in result.text
    assert db.get(settings.KEY) is None


def test_unavailable_store_does_not_restore_deployment_access(platform, monkeypatch):
    client, db = platform
    monkeypatch.setenv("TASI_VM_USERS", "*")
    monkeypatch.setenv("TASI_VM_HOST", "node.example")
    db.set(settings.KEY, {"version": "old", "node": {"host": "incomplete"}})
    with pytest.raises(settings.SettingsUnavailable):
        vm.authorize("alice")
    response = client.get("/sandbox/status", headers=login(client, "admin"))
    assert response.status_code == 503 and "incomplete" not in response.text


def test_concurrent_writes_from_separate_connections(tmp_path):
    databases = [SQLiteClient(str(tmp_path / "config.db")) for _ in range(2)]
    def save(idx):
        return databases[idx].compare_and_set_json(settings.KEY, None, {"version": str(idx)})
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(save, range(2)))
    assert sum(results) == 1
    assert databases[0].get(settings.KEY) == {"version": str(results.index(True))}


def test_redis_settings_preserve_newer_edits():
    redis = pytest.importorskip("redis")
    db = RedisClient.__new__(RedisClient)
    db.client = MagicMock()
    pipe = db.client.pipeline.return_value.__enter__.return_value
    pipe.get.return_value = b'{"version":"1"}'
    previous = {"version": "1"}
    assert not db.compare_and_set_json(settings.KEY, None, previous)
    pipe.execute.assert_not_called()
    pipe.execute.side_effect = redis.WatchError()
    assert not db.compare_and_set_json(settings.KEY, previous, {"version": "2"})
    pipe.set.assert_called_once()
    pipe.execute.side_effect = None
    assert db.compare_and_set_json(settings.KEY, previous, None)
    pipe.delete.assert_called_once_with(settings.KEY)


SIZE = {"vcpus": 3, "memory_mib": 3072, "data_gib": 24}


def test_execution_offline_persistence_and_platform_authority(platform, monkeypatch):
    client, db = platform
    monkeypatch.setattr(wire, "admin", lambda *a: pytest.fail("Offline save must be local"))
    headers = login(client, "admin")
    status = client.get("/sandbox/status", headers=headers).json()
    initial = status["vm_execution"]
    assert initial["runtime"] == "docker" and initial["resources"] is None
    value = {**initial, "runtime": "native", "resources": SIZE}
    result = client.put("/sandbox/vm/execution", json=value, headers=headers)
    assert result.status_code == 200, result.text
    saved = result.json()["vm_execution"]
    assert saved == client.get("/sandbox/status", headers=headers).json()["vm_execution"]
    assert saved == db.get(settings.EXECUTION_KEY)
    assert saved["resources"] == SIZE and saved["runtime"] == "native"
    assert saved["revision"] != initial["revision"]
    assert result.json()["vm_settings"] == status["vm_settings"]
    assert result.json()["vm_required"] and not result.json()["vm_configured"]
    assert client.put("/sandbox/vm/execution", json=initial, headers=headers).status_code == 409
    with pytest.raises(PermissionError):
        RemoteApp(request(), {"agent_class": "LoopAgent"})
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    override = {"runtime": "docker", "resources": {"vcpus": 32}, "type": "run"}
    req = request().model_copy(update={"agent_args": override})
    app = RemoteApp(req, {"agent_class": "LoopAgent", "args": override})
    payload = app._payload()
    assert payload["type"] == "run_native" and payload["resources"] == SIZE
    assert not override.keys() & payload["args"].keys()
    assert not override.keys() & payload["config"]["args"].keys()

    for runtime, resources, expected in (("native", None, "run_native"),
                                         ("docker", SIZE, "run_sized"), ("docker", None, "run")):
        result = client.put("/sandbox/vm/execution", headers=headers,
                            json={**saved, "runtime": runtime, "resources": resources})
        saved = result.json()["vm_execution"]
        payload = app._payload()
        assert payload["type"] == expected and payload.get("resources") == resources
        assert ("resources" in payload) == (resources is not None)


def test_execution_admin_and_validation(platform, monkeypatch):
    client, db = platform
    body = {**settings.execution().model_dump(), "resources": SIZE}
    url = "/sandbox/vm/execution"
    assert client.put(url, headers=login(client, "alice"), json=body).status_code == 403
    headers = login(client, "admin")
    for bad in ({"runtime": "host"}, {"runtime": "disabled"}, {"host": "node.example"},
                {"resources": {}}, {"resources": {**SIZE, "vcpus": True}},
                {"resources": {**SIZE, "vcpus": 0}}, {"resources": {**SIZE, "memory_mib": "512"}},
                {"resources": {**SIZE, "data_gib": 2049}}, {"resources": {**SIZE, "extra": 1}}):
        assert client.put(url, headers=headers, json={**body, **bad}).status_code == 422
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
    assert client.put(url, headers=headers, json=body).status_code == 409
    assert db.get(settings.EXECUTION_KEY) is None


def test_execution_checks_provisioned_node(platform, monkeypatch):
    client, db = platform
    headers = login(client, "admin")
    monkeypatch.setenv("TASI_VM_HOST", "node.example")
    monkeypatch.setattr(settings, "tls_state", lambda: {"ca": True, "cert": True, "key": True})
    node = {"instances": [], "limits": {}}
    monkeypatch.setattr(wire, "admin", lambda op: node if op == "instances" else pytest.fail(op))
    body = {**settings.execution().model_dump(), "resources": SIZE}
    def save(**fields):
        return client.put("/sandbox/vm/execution", headers=headers, json={**body, **fields})
    assert save().status_code == 503  # old node
    node.update(resource_caps=SIZE, runtimes=["native"])
    assert save().status_code == 503  # no Docker on this template
    assert save(runtime="native", resources={**SIZE, "vcpus": 4}).status_code == 422
    assert db.get(settings.EXECUTION_KEY) is None
    assert save(runtime="native").status_code == 200
    assert settings.execution().resources == SIZE
    db.set(settings.EXECUTION_KEY, {"runtime": "native", "resources": {}})
    with pytest.raises(settings.SettingsUnavailable):
        settings.execution()
