from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Any, Dict, Optional

from fastapi import HTTPException, Request, Response, status
from src.api.security import (
    CSRF_COOKIE, RENEWAL_COOKIE, SESSION_COOKIE, bind_user_id, check_login_rate, create_browser_session,
    create_session, current_user, refresh_browser_session, request_token, require_admin, revoke_session,
    set_session_cookies,
)

from src.agent.tools.workspace_paths import get_workspace_base_path, normalize_user_id, sync_user_resources
from src.api.base_api import BaseResponse, raise_http_exception
from src.common.config import get_local_config_path
from src.common.constants import UserOperResultCode
from pydantic import BaseModel, Field, SecretStr


USER_ROLE_ADMIN = "admin"
USER_ROLE_USER = "user"
USER_ROLES = {USER_ROLE_ADMIN, USER_ROLE_USER}
PASSWORD_HASH_ALGORITHM = "pbkdf2_sha256"
PASSWORD_HASH_ROUNDS = 120_000
USER_STORE_DB_KEY = "system:user_store"


class RegisterUserRequest(BaseModel):
    username: str
    password: str
    phone: Optional[str] = None
    role: Optional[str] = None


class LoginUserRequest(BaseModel):
    username: str
    password: str


class UpdateUserProfileRequest(BaseModel):
    user_id: str
    username: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None


class AdminListUsersRequest(BaseModel):
    actor_user_id: str


class AdminAddUserPhoneRequest(BaseModel):
    actor_user_id: str
    phone: str


class AdminDeleteUserRequest(BaseModel):
    actor_user_id: str
    user_id: str


class AdminResetPasswordRequest(BaseModel):
    actor_user_id: str
    user_id: str
    new_password: SecretStr = Field(min_length=8, max_length=256)


class UserAuthResponse(BaseResponse):
    user_id: str
    username: str
    role: str
    phone: Optional[str] = None
    access_token: Optional[str] = None
    token_type: str = "bearer"


class UserProfileResponse(BaseResponse):
    user: Dict[str, Any]


class UserListResponse(BaseResponse):
    users: list[Dict[str, Any]]
    allowed_phones: list[Dict[str, Any]]


def get_user_store_path() -> Path:
    base_path = get_workspace_base_path()
    if base_path is not None:
        return base_path / "users.json"
    return get_local_config_path().parent / "users.json"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _empty_store() -> Dict[str, Any]:
    return {"users": {}, "allowed_phones": {}}


def _normalize_user_store(data: Any) -> Dict[str, Any]:
    if not isinstance(data, dict):
        return _empty_store()
    users = data.get("users")
    if not isinstance(users, dict):
        data["users"] = {}
    allowed_phones = data.get("allowed_phones")
    if not isinstance(allowed_phones, dict):
        data["allowed_phones"] = {}
    return data


def _get_user_db_client():
    from src.common.data_base import database_client

    return database_client


def _read_user_store() -> Dict[str, Any]:
    try:
        store = _get_user_db_client().get(USER_STORE_DB_KEY, None)
        if store is not None:
            return _normalize_user_store(store)
    except Exception:
        pass

    path = get_user_store_path()
    if not path.exists():
        return _empty_store()
    data = _normalize_user_store(json.loads(path.read_text(encoding="utf-8")))
    try:
        _get_user_db_client().set(USER_STORE_DB_KEY, data)
    except Exception:
        pass
    return data


def _write_user_store(store: Dict[str, Any]) -> None:
    store = _normalize_user_store(store)
    try:
        if not _get_user_db_client().set(USER_STORE_DB_KEY, store):
            raise RuntimeError("User store write failed")
    except Exception as exc:
        # Never report a successful password/permission change if the canonical
        # store was not updated; sessions are validated against that store.
        raise HTTPException(503, "Authentication service unavailable") from exc

    path = get_user_store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(store, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


def _hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PASSWORD_HASH_ROUNDS,
    ).hex()
    return f"{PASSWORD_HASH_ALGORITHM}${PASSWORD_HASH_ROUNDS}${salt}${digest}"


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, rounds, salt, expected = stored_hash.split("$", 3)
        if algorithm != PASSWORD_HASH_ALGORITHM:
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(rounds),
        ).hex()
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def _normalize_username(username: str) -> str:
    return normalize_user_id(username).lower()


def _normalize_phone(phone: Optional[str]) -> str:
    return "".join(ch for ch in str(phone or "").strip() if ch.isdigit() or ch == "+")


def _public_user(user: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "user_id": str(user.get("user_id") or ""),
        "username": str(user.get("username") or user.get("user_id") or ""),
        "role": str(user.get("role") or USER_ROLE_USER),
        "phone": str(user.get("phone") or ""),
        "created_at": str(user.get("created_at") or ""),
        "updated_at": str(user.get("updated_at") or ""),
    }


def _find_user_for_login(users: Dict[str, Any], username_or_phone: str) -> Optional[Dict[str, Any]]:
    user_id = _normalize_username(username_or_phone)
    user = users.get(user_id)
    if user:
        return user
    phone = _normalize_phone(username_or_phone)
    if not phone:
        return None
    for candidate in users.values():
        if _normalize_phone(candidate.get("phone")) == phone:
            return candidate
    return None


def ensure_default_admin_from_env() -> Optional[Dict[str, Any]]:
    username = str(os.getenv("DEFAULT_ADMIN_USERNAME") or "").strip() or "admin"
    password = str(os.getenv("DEFAULT_ADMIN_PASSWORD") or "")
    phone = _normalize_phone(os.getenv("DEFAULT_ADMIN_PHONE"))
    if not password:
        return None

    user_id = _normalize_username(username)
    store = _read_user_store()
    users = store.setdefault("users", {})
    allowed_phones = store.setdefault("allowed_phones", {})
    now = _utc_now()
    changed = False

    user = users.get(user_id)
    if user is None:
        user = {
            "user_id": user_id,
            "username": username,
            "password_hash": _hash_password(password),
            "phone": phone,
            "role": USER_ROLE_ADMIN,
            "created_at": now,
            "updated_at": now,
        }
        users[user_id] = user
        changed = True
    else:
        if user.get("role") != USER_ROLE_ADMIN:
            user["role"] = USER_ROLE_ADMIN
            changed = True
        if phone and not _normalize_phone(user.get("phone")):
            user["phone"] = phone
            changed = True
        if changed:
            user["updated_at"] = now

    if phone:
        phone_record = allowed_phones.get(phone)
        if not isinstance(phone_record, dict):
            phone_record = {
                "phone": phone,
                "created_by": user_id,
                "created_at": now,
            }
            allowed_phones[phone] = phone_record
            changed = True
        if phone_record.get("registered_user_id") != user_id:
            phone_record["registered_user_id"] = user_id
            phone_record["registered_at"] = now
            changed = True

    if changed:
        _write_user_store(store)
        sync_user_resources(user_id)

    return _public_user(user)


def _require_admin(store: Dict[str, Any], actor_user_id: str) -> Dict[str, Any]:
    if current_user() is not None:
        require_admin()
        actor_user_id = bind_user_id(actor_user_id, actor=True)
    actor = store.get("users", {}).get(_normalize_username(actor_user_id))
    if not actor or actor.get("role") != USER_ROLE_ADMIN:
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_TOKEN_INVALID,
            "Admin permission required",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    return actor


def _response_for_user(user: Dict[str, Any], message: str) -> UserAuthResponse:
    return UserAuthResponse(
        result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
        result_message=message,
        user_id=str(user.get("user_id") or ""),
        username=str(user.get("username") or user.get("user_id") or ""),
        role=str(user.get("role") or USER_ROLE_USER),
        phone=str(user.get("phone") or "") or None,
    )


def _start_user_session(user: dict, request: Request | None, response: Response | None) -> str | None:
    if response is not None and request is not None and request.headers.get("x-tasi-session") == "renewable":
        create_browser_session(response, user)
        return None
    token, csrf = create_session(user)
    if response is not None:
        set_session_cookies(response, token, csrf)
    return token


async def register_user_api(req: Annotated[RegisterUserRequest, "RegisterUserRequest description"], response: Response = None, request: Request = None):
    try:
        username = (req.username or "").strip()
        password = req.password or ""
        if not username:
            raise ValueError("username is required")
        if not password:
            raise ValueError("password is required")

        store = _read_user_store()
        users = store.setdefault("users", {})
        if not users:
            raise HTTPException(403, "Administrator must be provisioned by the operator")
        allowed_phones = store.setdefault("allowed_phones", {})
        user_id = _normalize_username(username)
        if user_id in users or user_id in store.get("retired_user_ids", []):
            raise_http_exception(
                UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
                "User already exists",
                status_code=status.HTTP_409_CONFLICT,
            )

        phone = _normalize_phone(req.phone)
        if users:
            if not phone:
                raise ValueError("phone is required")
            phone_record = allowed_phones.get(phone)
            if not phone_record:
                raise_http_exception(
                    UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
                    "Phone is not allowed to register",
                    status_code=status.HTTP_403_FORBIDDEN,
                )
            if phone_record.get("registered_user_id"):
                raise_http_exception(
                    UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
                    "Phone is already registered",
                    status_code=status.HTTP_409_CONFLICT,
                )

        role = USER_ROLE_USER

        if phone:
            for existing_user in users.values():
                if _normalize_phone(existing_user.get("phone")) == phone:
                    raise_http_exception(
                        UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
                        "Phone is already registered",
                        status_code=status.HTTP_409_CONFLICT,
                    )
            allowed_phones.setdefault(
                phone,
                {
                    "phone": phone,
                    "created_by": user_id,
                    "created_at": _utc_now(),
                    "registered_user_id": None,
                },
            )

        user = {
            "user_id": user_id,
            "username": username,
            "role": role,
            "phone": phone,
            "password_hash": _hash_password(password),
            "created_at": _utc_now(),
            "updated_at": _utc_now(),
        }
        users[user_id] = user
        if phone:
            allowed_phones[phone]["registered_user_id"] = user_id
            allowed_phones[phone]["registered_at"] = _utc_now()
        _write_user_store(store)
        sync_user_resources(user_id)
        result = _response_for_user(user, "Registered successfully")
        result.access_token = _start_user_session(user, request, response)
        return result
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
            "Failed to register user",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def login_user_api(req: Annotated[LoginUserRequest, "LoginUserRequest description"], response: Response = None, request: Request = None):
    try:
        username = (req.username or "").strip()
        password = req.password or ""
        user = _find_user_for_login(_read_user_store().get("users", {}), username)
        if request is not None:
            check_login_rate(request, username)
        if not user or not _verify_password(password, str(user.get("password_hash") or "")):
            raise_http_exception(
                UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
                "Invalid username or password",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        sync_user_resources(str(user.get("user_id") or username))
        result = _response_for_user(user, "Logged in successfully")
        result.access_token = _start_user_session(user, request, response)
        return result
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
            "Failed to login user",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def session_user_api():
    actor = current_user()
    if actor is None:
        raise HTTPException(401, "Authentication required")
    user = _read_user_store().get("users", {}).get(actor["user_id"])
    return {"user": _public_user(user), "result_code": 0, "result_message": "Success"}


async def refresh_user_session_api(response: Response):
    actor = current_user()
    if not actor or not actor.get("renewal_id"):
        raise HTTPException(401, "Session expired or invalid")
    refresh_browser_session(response, actor)


async def logout_user_api(request: Request, response: Response):
    token, _ = request_token(request)
    revoke_session(token, (current_user() or {}).get("renewal_id", ""))
    response.delete_cookie(SESSION_COOKIE, path="/")
    response.delete_cookie(RENEWAL_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")
    return BaseResponse(result_code=0, result_message="Logged out successfully")


async def get_user_profile_api(user_id: Optional[str] = None):
    try:
        if current_user() is not None:
            user_id = bind_user_id(user_id, self_only=True)
        store = _read_user_store()
        user = store.get("users", {}).get(_normalize_username(user_id or ""))
        if not user:
            raise_http_exception(
                UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
                "User does not exist",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return UserProfileResponse(
            result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
            result_message="Success",
            user=_public_user(user),
        )
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
            f"Failed to get user profile: {e}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def update_user_profile_api(req: Annotated[UpdateUserProfileRequest, "UpdateUserProfileRequest description"], response: Response = None):
    try:
        if current_user() is not None:
            req.user_id = bind_user_id(req.user_id, self_only=True)
        store = _read_user_store()
        user_id = _normalize_username(req.user_id)
        user = store.get("users", {}).get(user_id)
        if not user:
            raise_http_exception(
                UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
                "User does not exist",
                status_code=status.HTTP_404_NOT_FOUND,
            )

        username = (req.username or "").strip()
        if username:
            user["username"] = username

        if req.new_password:
            if not req.current_password or not _verify_password(req.current_password, str(user.get("password_hash") or "")):
                raise_http_exception(
                    UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
                    "Current password is incorrect",
                    status_code=status.HTTP_401_UNAUTHORIZED,
                )
            user["password_hash"] = _hash_password(req.new_password)

        user["updated_at"] = _utc_now()
        _write_user_store(store)
        if req.new_password and response is not None:
            response.delete_cookie(SESSION_COOKIE, path="/")
            response.delete_cookie(RENEWAL_COOKIE, path="/")
            response.delete_cookie(CSRF_COOKIE, path="/")
        return UserProfileResponse(
            result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
            result_message="Profile updated successfully",
            user=_public_user(user),
        )
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
            f"Failed to update user profile: {e}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def list_users_api(req: Annotated[AdminListUsersRequest, "AdminListUsersRequest description"]):
    try:
        store = _read_user_store()
        _require_admin(store, req.actor_user_id)
        users = [_public_user(user) for user in store.get("users", {}).values()]
        allowed_phones = []
        for record in store.get("allowed_phones", {}).values():
            allowed_phones.append(
                {
                    "phone": str(record.get("phone") or ""),
                    "created_by": str(record.get("created_by") or ""),
                    "created_at": str(record.get("created_at") or ""),
                    "registered_user_id": str(record.get("registered_user_id") or ""),
                    "registered_at": str(record.get("registered_at") or ""),
                }
            )
        return UserListResponse(
            result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
            result_message="Success",
            users=sorted(users, key=lambda item: item["created_at"]),
            allowed_phones=sorted(allowed_phones, key=lambda item: item["created_at"]),
        )
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
            f"Failed to list users: {e}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def add_user_phone_api(req: Annotated[AdminAddUserPhoneRequest, "AdminAddUserPhoneRequest description"]):
    try:
        store = _read_user_store()
        actor = _require_admin(store, req.actor_user_id)
        phone = _normalize_phone(req.phone)
        if not phone:
            raise ValueError("phone is required")
        allowed_phones = store.setdefault("allowed_phones", {})
        allowed_phones.setdefault(
            phone,
            {
                "phone": phone,
                "created_by": actor.get("user_id"),
                "created_at": _utc_now(),
                "registered_user_id": None,
            },
        )
        _write_user_store(store)
        return UserListResponse(
            result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
            result_message="Phone added successfully",
            users=[_public_user(user) for user in store.get("users", {}).values()],
            allowed_phones=list(allowed_phones.values()),
        )
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
            f"Failed to add user phone: {e}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )


async def reset_user_password_api(req: AdminResetPasswordRequest) -> BaseResponse:
    store = _read_user_store()
    actor = _require_admin(store, req.actor_user_id)
    if req.user_id == actor["user_id"]:
        raise HTTPException(403, "Use your profile to change your own password")
    user = store["users"].get(req.user_id)
    if not user:
        raise HTTPException(404, "User does not exist")
    password = req.new_password.get_secret_value()
    if not password.strip():
        raise HTTPException(400, "Password cannot be blank")

    # Both login sessions and published chat tokens check this hash on every request.
    user["password_hash"] = _hash_password(password)
    user["updated_at"] = _utc_now()
    _write_user_store(store)
    return BaseResponse(result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
                        result_message="Password reset successfully")


async def delete_user_api(req: Annotated[AdminDeleteUserRequest, "AdminDeleteUserRequest description"]):
    try:
        store = _read_user_store()
        actor = _require_admin(store, req.actor_user_id)
        user_id = _normalize_username(req.user_id)
        if user_id == actor.get("user_id"):
            raise ValueError("cannot delete current admin user")
        users = store.setdefault("users", {})
        user = users.get(user_id)
        if not user:
            raise_http_exception(
                UserOperResultCode.USER_RESULT_CODE_LOGIN_FAILED,
                "User does not exist",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        if user.get("role") == USER_ROLE_ADMIN:
            other_admins = [item for key, item in users.items() if key != user_id and item.get("role") == USER_ROLE_ADMIN]
            if not other_admins:
                raise ValueError("cannot delete the last admin user")
        phone = _normalize_phone(user.get("phone"))
        del users[user_id]
        store.setdefault("retired_user_ids", []).append(user_id)
        if phone and phone in store.get("allowed_phones", {}):
            store["allowed_phones"][phone]["registered_user_id"] = None
            store["allowed_phones"][phone].pop("registered_at", None)
        _write_user_store(store)
        return UserListResponse(
            result_code=UserOperResultCode.USER_RESULT_CODE_SUCCESS,
            result_message="User deleted successfully",
            users=[_public_user(item) for item in users.values()],
            allowed_phones=list(store.get("allowed_phones", {}).values()),
        )
    except Exception as e:
        if e.__class__.__name__ == "HTTPException":
            raise
        raise_http_exception(
            UserOperResultCode.USER_RESULT_CODE_REGISTER_FAILED,
            f"Failed to delete user: {e}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
