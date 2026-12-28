"""Session authentication at the ASGI boundary and identity binding for HTTP routes.

Only opaque, random session tokens leave the server. The database stores their
hashes; user roles and password fingerprints are checked on every request.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
import secrets
import time
from contextvars import ContextVar
from urllib.parse import parse_qsl, urlencode

from fastapi import HTTPException, Request, Response
from fastapi.routing import APIRoute
from starlette.datastructures import FormData, QueryParams
from starlette.requests import HTTPConnection
from starlette.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from src.common.config import named_setting


SESSION_COOKIE = "tasi_session"
CSRF_COOKIE = "tasi_csrf"
RENEWAL_COOKIE = "tasi_renewal"
SESSION_PREFIX = "security:session:"
RENEWAL_PREFIX = "security:renewal:"
RENEWAL_REQUIRED = "X-Tasi-Session-Expired"
RENEWAL_PATH = "/user/session/refresh"
PUBLIC_ROUTES = {
    ("GET", "/"), ("GET", "/agent/oauth/callback"), ("POST", "/user/login"), ("POST", "/user/register"),
    ("GET", "/file/onlyoffice/source"),  # This route authenticates the Docs outbox JWT and file grant.
    ("GET", "/settings/brand"),
}
ADMIN_USER_ROUTES = {"/user/list", "/user/phones", "/user/delete", "/user/reset_password"}
_principal: ContextVar[dict | None] = ContextVar("authenticated_user", default=None)


def current_user() -> dict | None:
    """None is reserved for trusted in-process callers, never network requests."""
    return _principal.get()


def _db():
    from src.api.sys_api.user_api import _get_user_db_client
    return _get_user_db_client()


def _users():
    from src.api.sys_api.user_api import _read_user_store
    return _read_user_store().get("users", {})


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def session_ttl() -> int:
    return max(300, min(int(named_setting("access", "session_seconds", "TASI_SESSION_TTL", 28800)), 86400))


def _session_record(user: dict, ttl: int) -> dict:
    return {"user_id": user["user_id"], "expires_at": time.time() + ttl,
            "password_fingerprint": _digest(user["password_hash"]), "csrf": secrets.token_urlsafe(32)}


def _store_token(prefix: str, token: str, record: dict, ttl: int) -> None:
    if not _db().set(prefix + _digest(token), record, ex=ttl, nx=True):
        raise HTTPException(503, "Authentication service unavailable")


def create_session(user: dict) -> tuple[str, str]:
    ttl = session_ttl()
    token = secrets.token_urlsafe(32)
    record = _session_record(user, ttl)
    _store_token(SESSION_PREFIX, token, record, ttl)
    return token, record["csrf"]


def revoke_session(token: str, renewal_id: str = "") -> None:
    if renewal_id:
        _db().delete(RENEWAL_PREFIX + renewal_id)
    if token:
        _db().delete(SESSION_PREFIX + _digest(token))


def _set_cookie(response, name, value, ttl, *, httponly):
    secure = str(named_setting("access", "secure_cookies", "TASI_COOKIE_SECURE", True)).lower() != "false"
    response.set_cookie(name, value, max_age=ttl, httponly=httponly, secure=secure, samesite="strict", path="/")
    response.headers["Cache-Control"] = "no-store"


def set_session_cookies(response: Response, token: str, csrf: str) -> None:
    _set_cookie(response, SESSION_COOKIE, token, session_ttl(), httponly=True)
    _set_cookie(response, CSRF_COOKIE, csrf, session_ttl(), httponly=False)


def _issue_browser_access(response, record, renewal_id):
    now = time.time()
    remaining = record["expires_at"] - now
    if remaining <= 0:
        raise HTTPException(401, "Session expired or invalid")
    ttl = min(3600, session_ttl() // 2, math.ceil(remaining))
    token = secrets.token_urlsafe(32)
    access = {**record, "renewal_id": renewal_id, "expires_at": min(record["expires_at"], now + ttl)}
    _store_token(SESSION_PREFIX, token, access, ttl)
    _set_cookie(response, SESSION_COOKIE, token, ttl, httponly=True)


def create_browser_session(response: Response, user: dict) -> None:
    ttl = session_ttl()
    renewal = secrets.token_urlsafe(32)
    record = _session_record(user, ttl)
    _store_token(RENEWAL_PREFIX, renewal, record, ttl)
    _issue_browser_access(response, record, _digest(renewal))
    _set_cookie(response, RENEWAL_COOKIE, renewal, ttl, httponly=True)
    _set_cookie(response, CSRF_COOKIE, record["csrf"], ttl, httponly=False)


def refresh_browser_session(response: Response, actor: dict) -> None:
    renewal_id = actor["renewal_id"]
    record = _valid_record(RENEWAL_PREFIX + renewal_id)
    _issue_browser_access(response, record, renewal_id)


def allowed_origins() -> list[str]:
    values = named_setting("access", "allowed_origins", "TASI_ALLOWED_ORIGINS", "")
    values = values if isinstance(values, list) else str(values).replace("\n", ",").split(",")
    origins = [value.strip().rstrip("/") for value in values if value.strip()]
    if "*" in origins:
        raise RuntimeError("TASI_ALLOWED_ORIGINS must list explicit origins")
    return origins


class ConfiguredCORSMiddleware(CORSMiddleware):
    def is_allowed_origin(self, origin: str) -> bool:
        return origin in allowed_origins()


def check_origin(connection: HTTPConnection) -> None:
    origin = connection.headers.get("origin")
    if not origin:
        if connection.headers.get("sec-fetch-site") == "cross-site":
            raise HTTPException(403, "Untrusted origin")
        return  # non-browser clients authenticate with Bearer credentials
    expected = f"{connection.url.scheme.replace('ws', 'http')}://{connection.headers.get('host', '')}"
    if origin.rstrip("/") not in {expected, *allowed_origins()}:
        raise HTTPException(403, "Untrusted origin")


def request_token(connection: HTTPConnection) -> tuple[str, bool]:
    authorization = connection.headers.get("authorization")
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})
        return token, False
    return connection.cookies.get(SESSION_COOKIE, ""), True


def _valid_record(key: str) -> dict:
    record = _db().get(key)
    if not isinstance(record, dict) or record.get("expires_at", 0) <= time.time():
        raise HTTPException(401, "Session expired or invalid")
    return record


def _session_actor(record: dict, renewal_id: str = "") -> dict:
    user = _users().get(record.get("user_id"))
    if not user or not hmac.compare_digest(record.get("password_fingerprint", ""), _digest(user.get("password_hash", ""))):
        raise HTTPException(401, "Session expired or invalid")
    return {"user_id": user["user_id"], "role": user.get("role", "user"), "csrf": record["csrf"], "renewal_id": renewal_id}


def _check_csrf(connection, expected: str) -> None:
    csrf = connection.headers.get("x-csrf-token", "")
    if not csrf or not hmac.compare_digest(csrf, expected):
        raise HTTPException(403, "CSRF validation failed")


def authenticate(connection: HTTPConnection) -> dict:
    token, cookie_auth = request_token(connection)
    if not token or len(token) > 256:
        raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
    record = _valid_record(SESSION_PREFIX + _digest(token))
    renewal_id = record.get("renewal_id", "")
    if renewal_id:
        _valid_record(RENEWAL_PREFIX + renewal_id)
    actor = _session_actor(record, renewal_id)
    if connection.scope["type"] == "websocket" or (cookie_auth and connection.scope.get("method") not in {"GET", "HEAD", "OPTIONS"}):
        check_origin(connection)
        if connection.scope["type"] != "websocket":
            _check_csrf(connection, actor["csrf"])
    return actor


def _authenticate_renewal(connection: HTTPConnection) -> dict:
    token = connection.cookies.get(RENEWAL_COOKIE, "")
    if not token or len(token) > 256 or connection.headers.get("authorization"):
        raise HTTPException(401, "Session expired or invalid")
    check_origin(connection)
    renewal_id = _digest(token)
    actor = _session_actor(_valid_record(RENEWAL_PREFIX + renewal_id), renewal_id)
    _check_csrf(connection, actor["csrf"])
    return actor


def _authenticate_request(connection: HTTPConnection, method: str | None, path: str) -> dict:
    if (method, path) == ("POST", RENEWAL_PATH):
        return _authenticate_renewal(connection)
    try:
        return authenticate(connection)
    except HTTPException as exc:
        if (exc.status_code != 401 or connection.scope["type"] != "http"
                or not connection.cookies.get(RENEWAL_COOKIE) or connection.headers.get("authorization")):
            raise
        if (method, path) == ("POST", "/user/logout"):
            return _authenticate_renewal(connection)
        # Signal only failures at the auth boundary, before the route can act.
        raise HTTPException(401, exc.detail, headers={**(exc.headers or {}), RENEWAL_REQUIRED: "1"}) from exc


def bind_user_id(value, *, actor: bool = False, self_only: bool = False) -> str:
    user = current_user()
    if user is None:
        raise HTTPException(401, "Authentication required")
    if value and str(value) != user["user_id"] and (actor or self_only or user["role"] != "admin"):
        raise HTTPException(403, "Access denied")
    return str(value or user["user_id"])


def require_admin() -> None:
    user = current_user()
    if user is not None and user["role"] != "admin":
        raise HTTPException(403, "Admin permission required")


def check_login_rate(connection: HTTPConnection, username: str) -> None:
    window = 300
    bucket = int(time.time()) // window
    client = connection.client.host if connection.client else "unknown"
    for kind, value, limit in (("ip", client, 100), ("account", username.strip().lower(), 10)):
        key = f"security:login:{kind}:{_digest(value)}:{bucket}"
        count = _db().incr(key)
        _db().expire(key, window * 2)
        if count > limit:
            raise HTTPException(429, "Too many login attempts", headers={"Retry-After": str(window)})


class AuthenticationMiddleware:
    """Default deny, including routes added in future and WebSocket aliases."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] not in {"http", "websocket"}:
            return await self.app(scope, receive, send)
        connection = HTTPConnection(scope)
        method, path = scope.get("method"), scope["path"]
        # Only genuine preflight requests bypass auth; CORS handles their policy.
        preflight = method == "OPTIONS" and connection.headers.get("access-control-request-method")
        try:
            if (method, path) in PUBLIC_ROUTES or preflight:
                if method == "POST":
                    check_origin(connection)
                if path == "/user/register" and str(named_setting(
                    "access", "allow_registration", "TASI_ALLOW_REGISTRATION", False,
                )).lower() != "true":
                    raise HTTPException(403, "Registration is disabled")
                return await self.app(scope, receive, send)
            if (method, path) == ("POST", "/chat/embed"):
                from src.api.chat_api.web_embed import authenticate_embed
                user = authenticate_embed(connection)
            else:
                user = _authenticate_request(connection, method, path)
            scope.setdefault("state", {})["user"] = user
            context_token = _principal.set(user)
            try:
                if os.getenv("TASI_EXECUTION_NODES"):
                    from src.api.execution_nodes import maybe_proxy

                    if await maybe_proxy(_db(), scope, receive, send, user):
                        return
                node = os.getenv("TASI_EXECUTION_NODE_ID", "")
                if node:
                    import asyncio
                    from src.api.execution_nodes import worker_access

                    if not await asyncio.to_thread(worker_access, _db(), node, path, user):
                        raise HTTPException(403, "Account is assigned to another execution node")
                if scope["type"] == "websocket":
                    params = list(parse_qsl(scope.get("query_string", b"").decode()))
                    params = [(key, bind_user_id(value) if key == "user_id" else value) for key, value in params]
                    if not any(key == "user_id" for key, _ in params):
                        params.append(("user_id", user["user_id"]))
                    scope["query_string"] = urlencode(params).encode()

                    async def authenticated_receive():
                        # Recheck revocation/expiry throughout long-lived sockets.
                        message = await receive()
                        try:
                            renewal_id = user["renewal_id"]
                            if renewal_id and not connection.headers.get("authorization"):
                                # An open browser socket keeps the cookies from its handshake.
                                fresh_user = _session_actor(_valid_record(RENEWAL_PREFIX + renewal_id), renewal_id)
                            else:
                                fresh_user = authenticate(HTTPConnection(scope))
                            _principal.set(fresh_user)
                            if message.get("type") == "websocket.receive" and message.get("text"):
                                try:
                                    payload = json.loads(message["text"])
                                except ValueError:
                                    return message
                                if isinstance(payload, dict):
                                    payload["user_id"] = bind_user_id(payload.get("user_id"))
                                    message["text"] = json.dumps(payload)
                        except HTTPException as exc:
                            code = 4401 if exc.status_code == 401 else 4403
                            await send({"type": "websocket.close", "code": code})
                            return {"type": "websocket.disconnect", "code": code}
                        return message
                    return await self.app(scope, authenticated_receive, send)
                async def private_send(message):
                    if message["type"] == "http.response.start":
                        message["headers"] = list(message.get("headers", [])) + [(b"cache-control", b"no-store")]
                        if path == "/file/render":
                            # User-authored HTML must not run with the app's origin.
                            message["headers"] += [(b"content-security-policy", b"sandbox allow-scripts allow-downloads; default-src 'none'; script-src 'unsafe-inline' https:; img-src data: blob: https:; style-src 'unsafe-inline' https:; font-src data: https:; connect-src https:"),
                                                   (b"x-content-type-options", b"nosniff")]
                    await send(message)
                return await self.app(scope, receive, private_send)
            finally:
                _principal.reset(context_token)
        except HTTPException as exc:
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 4401 if exc.status_code == 401 else 4403})
            else:
                await JSONResponse({"detail": exc.detail}, status_code=exc.status_code,
                                   headers={"Cache-Control": "no-store", **(exc.headers or {})})(scope, receive, send)


class AuthorizedRoute(APIRoute):
    """Bind legacy query, JSON and multipart identities before model parsing."""
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def authorized(request: Request):
            if (request.method, request.url.path) in PUBLIC_ROUTES:
                return await handler(request)
            if current_user() is None:
                raise HTTPException(401, "Authentication required")
            if request.url.path.startswith("/sandbox/"):
                require_admin()
            if request.url.path in ADMIN_USER_ROUTES or request.url.path in {
                "/llm/update_llm_configs", "/agent/update_mcp_configs"
            }:
                require_admin()
            self_only = request.url.path in {
                "/user/profile", "/user/personalization", "/user/personalization/suggestions",
                "/user/personalization/learned",
            }
            params = list(request.query_params.multi_items())
            params = [(key, bind_user_id(value, actor=key == "actor_user_id", self_only=self_only)
                       if key in {"user_id", "actor_user_id"} else value) for key, value in params]
            if not any(key == "user_id" for key, _ in params):
                params.append(("user_id", bind_user_id(None)))
            request.scope["query_string"] = urlencode(params).encode()
            request._query_params = QueryParams(request.scope["query_string"])
            content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
            if ((content_type == "application/json" or content_type.endswith("+json") or not content_type)
                    and await request.body()):
                try:
                    payload = await request.json()
                except ValueError:
                    raise HTTPException(400, "Invalid JSON")
                if isinstance(payload, dict):
                    payload["user_id"] = bind_user_id(payload.get("user_id"), self_only=self_only)
                    if "actor_user_id" in payload or request.url.path in ADMIN_USER_ROUTES:
                        payload["actor_user_id"] = bind_user_id(payload.get("actor_user_id"), actor=True)
                    request._body = json.dumps(payload).encode()
                    request._json = payload
            elif content_type in {"multipart/form-data", "application/x-www-form-urlencoded"}:
                form = await request.form()
                items = []
                for key, value in form.multi_items():
                    if key in {"user_id", "actor_user_id"}:
                        value = bind_user_id(value, actor=key == "actor_user_id")
                    elif key == "data" and isinstance(value, str):
                        try:
                            payload = json.loads(value)
                        except ValueError:
                            raise HTTPException(400, "Invalid form data")
                        if not isinstance(payload, dict):
                            raise HTTPException(400, "Invalid form data")
                        payload["user_id"] = bind_user_id(payload.get("user_id"))
                        value = json.dumps(payload)
                    items.append((key, value))
                request._form = FormData(items)
            return await handler(request)

        return authorized
