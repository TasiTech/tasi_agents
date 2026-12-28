from __future__ import annotations

import asyncio
from threading import get_ident
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.api.sys_api import user_api
from src.api.sys_api.user_api import (
    AdminAddUserPhoneRequest,
    AdminDeleteUserRequest,
    AdminListUsersRequest,
    LoginUserRequest,
    RegisterUserRequest,
    UpdateUserProfileRequest,
    add_user_phone_api,
    delete_user_api,
    list_users_api,
    login_user_api,
    register_user_api,
    update_user_profile_api,
)


@pytest.fixture(autouse=True)
def fake_user_db(monkeypatch):
    class FakeUserDbClient:
        def __init__(self):
            self.values = {}

        def get(self, key, default=None):
            return self.values.get(key, default)

        def set(self, key, value, *args, **kwargs):
            self.values[key] = value
            return True

    fake_db = FakeUserDbClient()
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: fake_db)
    return fake_db


def test_operator_provisions_admin_and_registration_creates_normal_user(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {"agents": user_id})

    admin = _provision_admin(monkeypatch)
    asyncio.run(add_user_phone_api(AdminAddUserPhoneRequest(actor_user_id="admin", phone="13800138000")))
    user = asyncio.run(register_user_api(RegisterUserRequest(username="Alice", password="secret", phone="13800138000")))

    assert admin.result_code == 0
    assert admin.user_id == "admin"
    assert admin.role == "admin"
    assert user.user_id == "alice"
    assert user.role == "user"
    assert user.phone == "13800138000"


def test_register_requires_admin_added_phone_after_first_user(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {})

    _provision_admin(monkeypatch)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(register_user_api(RegisterUserRequest(username="Alice", password="secret", phone="13800138000")))

    assert exc.value.status_code == 403


def test_register_duplicate_user_fails(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {})

    _provision_admin(monkeypatch, "Alice")

    with pytest.raises(HTTPException) as exc:
        asyncio.run(register_user_api(RegisterUserRequest(username="Alice", password="secret")))

    assert exc.value.status_code == 409


def test_login_user(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    sync = Mock(return_value={})
    monkeypatch.setattr(user_api, "sync_user_resources", sync)

    _provision_admin(monkeypatch, "Alice")
    sync.assert_called_once_with("alice")
    sync.reset_mock()
    request_thread = get_ident()
    verification_threads = []
    verify = user_api._verify_password

    def verify_password(password, stored_hash):
        verification_threads.append(get_ident())
        return verify(password, stored_hash)

    monkeypatch.setattr(user_api, "_verify_password", verify_password)
    logged_in = asyncio.run(login_user_api(LoginUserRequest(username="Alice", password="secret")))

    assert logged_in.result_code == 0
    assert logged_in.user_id == "alice"
    assert logged_in.role == "admin"
    assert len(verification_threads) == 1 and verification_threads[0] != request_thread
    sync.assert_not_called()


def test_login_with_phone(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {})

    _provision_admin(monkeypatch)
    asyncio.run(add_user_phone_api(AdminAddUserPhoneRequest(actor_user_id="admin", phone="13800138000")))
    asyncio.run(register_user_api(RegisterUserRequest(username="Alice", password="secret", phone="13800138000")))
    logged_in = asyncio.run(login_user_api(LoginUserRequest(username="13800138000", password="secret")))

    assert logged_in.user_id == "alice"


def test_login_with_wrong_password_fails(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {})

    _provision_admin(monkeypatch, "Alice")

    with pytest.raises(HTTPException) as exc:
        asyncio.run(login_user_api(LoginUserRequest(username="Alice", password="wrong")))

    assert exc.value.status_code == 401


def test_update_profile_and_delete_user(monkeypatch, tmp_path) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {})

    _provision_admin(monkeypatch)
    asyncio.run(add_user_phone_api(AdminAddUserPhoneRequest(actor_user_id="admin", phone="13800138000")))
    asyncio.run(register_user_api(RegisterUserRequest(username="Alice", password="secret", phone="13800138000")))

    profile = asyncio.run(
        update_user_profile_api(
            UpdateUserProfileRequest(
                user_id="alice",
                username="Alice Zhang",
                current_password="secret",
                new_password="new-secret",
            )
        )
    )
    assert profile.user["username"] == "Alice Zhang"
    assert asyncio.run(login_user_api(LoginUserRequest(username="alice", password="new-secret"))).user_id == "alice"

    listed = asyncio.run(list_users_api(AdminListUsersRequest(actor_user_id="admin")))
    assert {user["user_id"] for user in listed.users} == {"admin", "alice"}

    deleted = asyncio.run(delete_user_api(AdminDeleteUserRequest(actor_user_id="admin", user_id="alice")))
    assert [user["user_id"] for user in deleted.users] == ["admin"]


def test_default_admin_from_env_written_to_database(monkeypatch, tmp_path, fake_user_db) -> None:
    store_path = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: store_path)
    monkeypatch.setattr(user_api, "sync_user_resources", lambda user_id: {"agents": user_id})
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", "Admin")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "secret")
    monkeypatch.setenv("DEFAULT_ADMIN_PHONE", "13800138000")

    admin = user_api.ensure_default_admin_from_env()
    store = fake_user_db.values[user_api.USER_STORE_DB_KEY]
    password_hash = store["users"]["admin"]["password_hash"]

    assert admin is not None
    assert admin["user_id"] == "admin"
    assert admin["role"] == "admin"
    assert store["users"]["admin"]["phone"] == "13800138000"
    assert store["allowed_phones"]["13800138000"]["registered_user_id"] == "admin"
    assert asyncio.run(login_user_api(LoginUserRequest(username="admin", password="secret"))).role == "admin"

    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "changed-secret")
    user_api.ensure_default_admin_from_env()

    assert fake_user_db.values[user_api.USER_STORE_DB_KEY]["users"]["admin"]["password_hash"] == password_hash
    assert asyncio.run(login_user_api(LoginUserRequest(username="admin", password="secret"))).user_id == "admin"
    with pytest.raises(HTTPException) as exc:
        asyncio.run(login_user_api(LoginUserRequest(username="admin", password="changed-secret")))
    assert exc.value.status_code == 401


def _provision_admin(monkeypatch, username="Admin"):
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", username)
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "secret")
    user = user_api.ensure_default_admin_from_env()
    return user_api._response_for_user(user, "Provisioned")


def test_api_starts_with_env_admin_on_fresh_workspace(tmp_path, monkeypatch) -> None:
    from importlib import import_module

    from src.agent.runtime.service import run_service
    from src.agent.sandbox import sandbox_service
    from src.api import execution_nodes
    from src.common.data_base import SQLiteClient

    application = import_module("src.app")
    database = tmp_path / "workspace" / "database.db"
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: SQLiteClient(str(database)))
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: tmp_path / "workspace" / "users.json")
    monkeypatch.setattr(user_api, "sync_user_resources", lambda *_: None)
    monkeypatch.setattr(execution_nodes, "configured_nodes", lambda: [])
    monkeypatch.delenv("TASI_EXECUTION_NODE_ID", raising=False)
    monkeypatch.setattr(application, "reload_global_config", lambda: None)
    monkeypatch.setattr(application, "warmup_startup_dependencies", lambda: None)
    monkeypatch.setattr(application.vm, "docker_execution", lambda: False)
    monkeypatch.setattr(application.vm, "required", lambda: True)
    monkeypatch.setattr(application.CronServiceRegistry, "start_all", lambda: None)
    monkeypatch.setattr(application.CronServiceRegistry, "stop_all", lambda: None)
    monkeypatch.setattr(application.AudioClientFactory, "shutdown_all", lambda: None)
    monkeypatch.setattr(run_service, "shutdown", lambda: None)
    monkeypatch.setattr(sandbox_service, "shutdown", lambda: None)
    monkeypatch.delenv("DEFAULT_ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("DEFAULT_ADMIN_PHONE", raising=False)
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "fixture-password")

    async def start():
        async with application.lifespan(application.app):
            pass

    assert not database.exists()
    asyncio.run(start())
    users = user_api._read_user_store()["users"]
    assert user_api._verify_password("fixture-password", users["admin"]["password_hash"])
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", "second")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "changed-fixture-password")
    asyncio.run(start())
    assert user_api._read_user_store()["users"] == users


def test_public_registration_cannot_bootstrap_admin(monkeypatch, tmp_path):
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: tmp_path / "users.json")
    with pytest.raises(HTTPException) as exc:
        asyncio.run(register_user_api(RegisterUserRequest(username="attacker", password="secret", role="admin")))
    assert exc.value.status_code == 403
