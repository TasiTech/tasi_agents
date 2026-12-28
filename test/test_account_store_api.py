import asyncio
import json
from unittest.mock import Mock

import pytest
from fastapi import HTTPException, Response

from src.api.sys_api import user_api
from test.test_api_security import MemoryDatabase, login, server


def test_account_store_reads_legacy_json_and_canonicalizes_corrupt_shapes(monkeypatch, tmp_path):
    database = MemoryDatabase()
    profile = tmp_path / "users.json"
    monkeypatch.setattr(user_api, "get_workspace_base_path", lambda: None)
    monkeypatch.setattr(user_api, "get_local_config_path", lambda: tmp_path / "config.yaml")
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: database)
    assert user_api.get_user_store_path() == profile
    assert user_api._read_user_store() == {"users": {}, "allowed_phones": {}}
    profile.write_text(json.dumps({"users": {"alice": {"user_id": "alice"}}, "allowed_phones": []}), encoding="utf-8")
    expected = {"users": {"alice": {"user_id": "alice"}}, "allowed_phones": {}}
    assert user_api._read_user_store() == expected
    assert database.get(user_api.USER_STORE_DB_KEY) == expected
    unavailable = Mock(get=Mock(side_effect=OSError("fixture DB down")), set=Mock(side_effect=OSError()))
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: unavailable)
    assert user_api._read_user_store() == expected
    assert user_api._normalize_user_store([]) == {"users": {}, "allowed_phones": {}}
    assert user_api._normalize_user_store({"users": [], "allowed_phones": []}) == {"users": {}, "allowed_phones": {}}
    assert not user_api._verify_password("anything", "malformed")
    assert not user_api._verify_password("anything", "unknown$1$salt$expected")


def test_operator_bootstrap_promotes_existing_account_without_changing_its_password(server, monkeypatch):
    _, _, accounts, _ = server
    assert user_api.ensure_default_admin_from_env() is None
    previous = accounts["users"]["alice"]["password_hash"]
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", "alice")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "bootstrap-password")
    monkeypatch.setenv("DEFAULT_ADMIN_PHONE", "12345678901")
    result = user_api.ensure_default_admin_from_env()
    assert result["role"] == "admin" and result["phone"] == "12345678901"
    assert accounts["allowed_phones"]["12345678901"]["registered_user_id"] == "alice"
    assert accounts["users"]["alice"]["password_hash"] == previous
    assert user_api.ensure_default_admin_from_env() == result


def test_account_registration_rejects_incomplete_duplicate_and_conflicting_details(server, monkeypatch):
    client, _, accounts, _ = server
    monkeypatch.setenv("TASI_ALLOW_REGISTRATION", "true")
    phone = "12345678901"
    accounts["allowed_phones"][phone] = {"phone": phone, "registered_user_id": None}
    payload = {"username": "new-account", "password": "fixture-password", "phone": phone}
    for patch in ({"username": " "}, {"password": ""}, {"phone": ""}):
        invalid = client.post("/user/register", json={**payload, **patch})
        assert invalid.status_code == 400
    accounts["users"]["bob"]["phone"] = phone
    assert client.post("/user/register", json=payload).status_code == 409
    del accounts["users"]["bob"]["phone"]
    registration = client.post("/user/register", json=payload)
    assert registration.status_code == 200, registration.text
    assert registration.json()["role"] == "user"
    duplicate = client.post("/user/register", json={**payload, "username": "another-account"})
    assert duplicate.status_code == 409
    assert "another-account" not in accounts["users"]
    assert client.post("/user/login", json={"username": "missing", "password": "fixture"}).status_code == 401
    assert client.post("/user/login", json={"username": "000000000", "password": "fixture"}).status_code == 401


def test_account_management_preserves_profile_and_phone_rules(server):
    client, _, accounts, _ = server
    alice = login(client)
    admin = login(client, "admin")
    wrong = client.put("/user/profile", headers=alice, json={"new_password": "replacement", "current_password": "wrong"})
    assert wrong.status_code == 401
    updated = client.put("/user/profile", headers=alice, json={"username": "New display name"})
    assert updated.status_code == 200 and updated.json()["user"]["username"] == "New display name"

    assert client.post("/user/phones", headers=admin, json={"phone": " "}).status_code == 400
    deletes = "/user/delete"
    assert client.request("DELETE", deletes, headers=admin, json={"user_id": "admin"}).status_code == 400
    assert client.request("DELETE", deletes, headers=admin, json={"user_id": "missing"}).status_code == 404
    phone = "12345678901"
    accounts["users"]["alice"]["phone"] = phone
    accounts["allowed_phones"][phone] = {"phone": phone, "registered_user_id": "alice", "registered_at": "fixture date"}
    listed = client.post("/user/list", headers=admin, json={}).json()
    assert listed["allowed_phones"][0]["registered_user_id"] == "alice"
    result = client.request("DELETE", deletes, headers=admin, json={"user_id": "alice"})
    assert result.status_code == 200
    assert accounts["allowed_phones"][phone]["registered_user_id"] is None
    assert "registered_at" not in accounts["allowed_phones"][phone]


def test_legacy_account_with_mismatched_id_cannot_remove_the_only_admin(server, monkeypatch):
    _, _, accounts, _ = server
    accounts["users"]["admin"]["user_id"] = "old-admin"
    write = Mock()
    monkeypatch.setattr(user_api, "_write_user_store", write)

    with pytest.raises(HTTPException) as denied:
        asyncio.run(user_api.delete_user_api(user_api.AdminDeleteUserRequest(
            actor_user_id="admin", user_id="admin",
        )))

    assert denied.value.status_code == 400
    assert "cannot delete the last admin user" in denied.value.detail["result_message"]
    assert accounts["users"]["admin"]["role"] == "admin"
    write.assert_not_called()


def test_trusted_account_callers_handle_missing_sessions_or_accounts_and_storage_errors(server, monkeypatch):
    with pytest.raises(HTTPException) as no_session:
        asyncio.run(user_api.session_user_api())
    assert no_session.value.status_code == 401
    with pytest.raises(HTTPException) as no_renewal:
        asyncio.run(user_api.refresh_user_session_api(Response()))
    assert no_renewal.value.status_code == 401
    with pytest.raises(HTTPException) as not_found:
        asyncio.run(user_api.get_user_profile_api("missing"))
    assert not_found.value.status_code == 404
    with pytest.raises(HTTPException) as not_found:
        asyncio.run(user_api.update_user_profile_api(user_api.UpdateUserProfileRequest(user_id="missing")))
    assert not_found.value.status_code == 404
    monkeypatch.setattr(user_api, "_read_user_store", Mock(side_effect=OSError("fixture unavailable")))
    operations = (
        user_api.login_user_api(user_api.LoginUserRequest(username="alice", password="fixture")),
        user_api.get_user_profile_api("alice"),
        user_api.update_user_profile_api(user_api.UpdateUserProfileRequest(user_id="alice")),
        user_api.list_users_api(user_api.AdminListUsersRequest(actor_user_id="admin")),
        user_api.add_user_phone_api(user_api.AdminAddUserPhoneRequest(actor_user_id="admin", phone="12345678901")),
        user_api.delete_user_api(user_api.AdminDeleteUserRequest(actor_user_id="admin", user_id="alice")),
    )
    for operation in operations:
        with pytest.raises(HTTPException) as failure:
            asyncio.run(operation)
        assert failure.value.status_code == 400
