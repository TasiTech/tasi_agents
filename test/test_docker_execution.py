"""Offline tests for the dedicated Docker controller and the Web execution boundary."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.agent import vm
from src.agent.sandbox import sandbox_service
from src.agent.vm import settings, wire
from src.agent.vm.node import NodeError, VMNode
from src.agent.vm.resources import DEFAULT_RESOURCES
from src.agent.vm.routing import block_host_tools
from src.common.data_base import SQLiteClient
from test.test_api_security import login, server
from test.test_vm_node import FakeKVM


@pytest.fixture(autouse=True)
def docker_mode(monkeypatch):
    for key in ("HOST", "PORT", "USERS", "CA", "CERT", "KEY"):
        monkeypatch.delenv("TASI_VM_" + key, raising=False)
    monkeypatch.setenv("TASI_EXECUTION_BACKEND", "docker")
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "false")
    monkeypatch.setenv("TASI_DOCKER_USERS", "alice")
    monkeypatch.setattr(vm, "CONTROLLER_SOCKET", Mock(is_socket=Mock(return_value=True)))
    monkeypatch.setattr(wire, "_dial", lambda *args: pytest.fail("Unexpected remote VM connection"))


@pytest.fixture
def web(server, monkeypatch, tmp_path):
    db = SQLiteClient(str(tmp_path / "platform.sqlite"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    return server[0], db


def test_explicit_docker_requires_external_execution_even_for_admin(monkeypatch):
    monkeypatch.setattr(vm, "_local_admin", lambda _: True)
    assert vm.docker_execution() and not vm.local_development()
    assert vm.required() and vm.required("admin") and vm.required("alice")
    assert sandbox_service.settings().mode == "vm" and sandbox_service.host_imports_blocked()
    with pytest.raises(PermissionError):
        block_host_tools("admin")
    with pytest.raises(PermissionError):
        sandbox_service.start("alice", ["must-not-run"])
    vm.validate_bind("0.0.0.0")


@pytest.mark.parametrize("name,value", [
    ("EXECUTION_BACKEND", None), ("EXECUTION_BACKEND", "unexpected"),
    ("REQUIRE_VM", "true"), ("REQUIRE_VM", None),
    ("ALLOW_LOCAL_EXECUTION", "true"), ("ALLOW_LOCAL_EXECUTION", None),
    *(("VM_" + key, "configured") for key in ("HOST", "PORT", "USERS", "CA", "CERT", "KEY")),
])
def test_mixed_or_incomplete_settings_never_select_docker_or_local_execution(monkeypatch, name, value):
    if value is None:
        monkeypatch.delenv("TASI_" + name)
    else:
        monkeypatch.setenv("TASI_" + name, value)
    assert not vm.docker_execution() and not vm.local_development()
    assert vm.required("admin")


@pytest.mark.parametrize("users,expected", [
    ("", set()), (" alice, bob,alice, ", {"alice", "bob"}),
    ("*", {"*"}), ("*,alice", set()), ("alice,*,bob", set()),
])
def test_controller_users_are_explicit_and_independent_of_vm_settings(monkeypatch, users, expected):
    monkeypatch.setenv("TASI_DOCKER_USERS", users)
    monkeypatch.setattr(settings, "current", lambda: pytest.fail("Unexpected VM settings lookup"))
    assert vm.allowed_users() == expected
    for user in ("alice", "bob", "admin", ""):
        if user and ("*" in expected or user in expected):
            vm.authorize(user)
        else:
            with pytest.raises(PermissionError):
                vm.authorize(user)


def _fake_socket(monkeypatch):
    channel = Mock()
    transport = SimpleNamespace(AF_UNIX=1, SOCK_STREAM=2, socket=Mock(return_value=channel))
    monkeypatch.setattr(wire, "socket", transport)
    return transport, channel


def test_web_connects_only_to_controller_socket(monkeypatch):
    transport, channel = _fake_socket(monkeypatch)
    assert wire.connect() is channel
    transport.socket.assert_called_once_with(transport.AF_UNIX, transport.SOCK_STREAM)
    channel.connect.assert_called_once_with(str(vm.CONTROLLER_SOCKET))
    assert [call.args[0] for call in channel.settimeout.call_args_list] == [8, 45]
    channel.close.assert_not_called()


@pytest.mark.parametrize("response", [True, False, None, 1, {"ready": True}, RuntimeError("offline")])
def test_only_a_ready_kata_controller_permits_tools(monkeypatch, response):
    from src.agent.vm.routing import chat_tool_status
    monkeypatch.setattr(wire, "admin", Mock(side_effect=[response]))
    assert chat_tool_status("alice") == ("ready" if response is True else "not_configured")
    wire.admin.assert_called_once_with("isolation")


def test_missing_controller_refuses_execution_without_switching_backends(web, monkeypatch):
    client, _ = web
    headers = login(client, "admin")
    vm.CONTROLLER_SOCKET.is_socket.return_value = False
    _, channel = _fake_socket(monkeypatch)
    channel.connect.side_effect = OSError("private controller detail")
    assert not vm.configured()
    with pytest.raises(RuntimeError, match="Docker execution controller unavailable"):
        wire.connect()
    channel.close.assert_called_once()
    status = client.get("/sandbox/status", headers=headers).json()
    assert not status["vm_configured"] and not status["docker"]["available"]
    assert status["execution_backend"] == "docker" and not status["local_dev"]
    result = client.get("/sandbox/vms", headers=headers)
    assert result.status_code == 503 and "private controller detail" not in result.text
    assert vm.required("alice") and vm.docker_execution()


def test_status_and_protected_settings_are_controller_specific(web, monkeypatch):
    client, db = web
    manager = Mock(side_effect=lambda op: True if op == "isolation" else {
        "isolation_ready": True, "instances": [], "limits": {}, "runtimes": ["docker"],
        "resource_caps": DEFAULT_RESOURCES})
    monkeypatch.setattr(wire, "admin", manager)
    monkeypatch.setattr(wire, "probe", lambda *args: pytest.fail("Unexpected VM probe"))
    user = login(client, "alice")
    admin = login(client, "admin")
    assert client.get("/sandbox/status", headers=user).status_code == 403
    assert client.get("/sandbox/vms", headers=user).status_code == 403
    manager.assert_not_called()
    response = client.get("/sandbox/status", headers=admin)
    assert response.status_code == 200, response.text
    state = response.json()
    assert state["execution_backend"] == "docker" and state["vm_configured"] and state["vm_users_enabled"]
    assert state["docker"]["available"] and not state["native"]["available"]
    assert "vm_settings" not in state and "alice" not in response.text
    assert client.get("/sandbox/vms", headers=admin).json()["instances"] == []
    assert [entry.args[0] for entry in manager.call_args_list] == ["isolation", "instances"]
    revision = "0" * 64
    payload = {"host": "example.invalid", "port": 9743, "users": ["*"], "revision": revision}
    assert client.put("/sandbox/vm/settings", json=payload, headers=admin).status_code == 409
    assert client.post("/sandbox/vm/test", json=payload, headers=admin).status_code == 409
    assert client.delete("/sandbox/vm/settings", params={"revision": revision}, headers=admin).status_code == 409
    assert db.get(settings.KEY) is None
    assert client.put("/sandbox/settings", json={"settings": {"mode": "disabled"}}, headers=admin).status_code == 409
    for legacy in ("images", "instances"):
        assert client.get("/sandbox/" + legacy, headers=admin).status_code == 409
    execution = state["vm_execution"]
    assert execution["runtime"] == "docker"
    endpoint = "/sandbox/vm/execution"
    assert client.put(endpoint, json=execution, headers=user).status_code == 403
    unsupported = client.put(endpoint, json={**execution, "runtime": "native"}, headers=admin)
    assert unsupported.status_code == 503  # Valid mode, unavailable on the Docker-only test node.
    too_large = {**DEFAULT_RESOURCES, "vcpus": DEFAULT_RESOURCES["vcpus"] + 1}
    assert client.put(endpoint, json={**execution, "resources": too_large}, headers=admin).status_code == 422
    accepted = client.put(endpoint, json={**execution, "resources": DEFAULT_RESOURCES}, headers=admin)
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["vm_execution"]["resources"] == DEFAULT_RESOURCES
    assert client.put(endpoint, json=execution, headers=admin).status_code == 409


def test_docker_machine_lookup_requires_current_active_lease(tmp_path):
    host = FakeKVM()
    node = VMNode(tmp_path, host)
    try:
        lease = node.acquire("alice", "one", "a")
        assert node.machine_for_lease(lease) == host.started[0]
        for field, wrong in (("user_id", "bob"), ("session_id", "two"), ("run_id", "b"),
                             ("generation", 99), ("cid", 99), ("vm_id", "other")):
            with pytest.raises(NodeError, match="cancelled"):
                node.machine_for_lease(replace(lease, **{field: wrong}))
        assert node.cancel("alice", "a")
        with pytest.raises(NodeError, match="cancelled"):
            node.machine_for_lease(lease)
        assert node.release(lease) and node.stop("alice")
        renewed = node.acquire("alice", "one", "b")
        assert renewed.generation == lease.generation + 1
        assert node.machine_for_lease(renewed) == host.started[-1]
        with pytest.raises(NodeError, match="cancelled"):
            node.machine_for_lease(lease)
        assert node.release(renewed)
        with pytest.raises(NodeError, match="cancelled"):
            node.machine_for_lease(renewed)
    finally:
        node.close()


def test_controller_rejects_expired_lease_before_next_reaper_cycle(tmp_path):
    now = [1000]
    node = VMNode(tmp_path, FakeKVM(), clock=lambda: now[0])
    try:
        lease = node.acquire("alice", "session", "run")
        now[0] += node.limits.lease_seconds
        with pytest.raises(NodeError, match="cancelled"):
            node.machine_for_lease(lease)
        assert not node.heartbeat(lease) and node.release(lease)
    finally:
        node.close()


def test_deployment_switch_preserves_separate_docker_and_native_vm_policies(tmp_path, monkeypatch):
    db = SQLiteClient(str(tmp_path / "switch.sqlite"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    with monkeypatch.context() as environment:
        environment.delenv("TASI_EXECUTION_BACKEND")
        environment.setenv("TASI_REQUIRE_VM", "true")
        assert not vm.docker_execution()
        settings.update_execution(settings.execution().model_copy(update={"runtime": "native"}), "admin")
        old = settings.execution()
        assert old.run_fields() == {"type": "run_native"}

    assert vm.docker_execution() and settings.execution().run_fields() == {"type": "run"}
    settings.update_execution(settings.execution().model_copy(update={"resources": DEFAULT_RESOURCES}), "admin")
    assert settings.execution().run_fields() == {"type": "run_sized", "resources": DEFAULT_RESOURCES}
    monkeypatch.delenv("TASI_EXECUTION_BACKEND")
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    assert settings.execution() == old
