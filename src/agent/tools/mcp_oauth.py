"""Account-scoped OAuth for trusted Streamable HTTP MCP providers."""
import asyncio
import base64
from contextlib import asynccontextmanager, contextmanager
import hashlib
import json
import os
import re
import secrets
import sqlite3
import stat
from tempfile import NamedTemporaryFile
import time
from urllib.parse import urlencode, urlsplit, urlunsplit

import requests


class OAuthError(ValueError):
    pass


KLING_PROFILES = {
    name: {
        "label": label, "url": f"{origin}/mcp/plugin", "issuer": f"{origin}/auth",
        "scope": "generation.create generation.read account.credit.read",
        "dynamic_registration": True,
    }
    for name, label, origin in (
        ("kling-ai", "Kling AI Global", "https://kling.ai"),
        ("kling-ai-cn", "Kling AI China", "https://klingai.com"),
    )
}


def https_url(value):
    if not isinstance(value, str):
        raise OAuthError("Invalid OAuth endpoint")
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment or url.query:
        raise OAuthError("OAuth endpoints require HTTPS without credentials, fragments or query parameters")
    return url


def profiles():
    raw = os.getenv("TASI_MCP_OAUTH_PROFILES", "")
    try:
        data = json.loads(raw) if raw else {}
    except ValueError as exc:
        raise OAuthError("Invalid MCP OAuth deployment configuration") from exc
    if not isinstance(data, dict) or len(data) > 16:
        raise OAuthError("Configure at most 16 MCP OAuth profiles")
    return {**KLING_PROFILES, **data}


def profile(name):
    config = profiles().get(name)
    if config is None:
        raise KeyError("OAuth profile not found")
    if not isinstance(config, dict):
        raise OAuthError("Invalid MCP OAuth profile")
    https_url(config.get("url"))
    https_url(config.get("issuer"))
    redirect = https_url(os.environ.get("TASI_MCP_OAUTH_REDIRECT_URI", ""))
    if not redirect.path.endswith("/agent/oauth/callback"):
        raise OAuthError("Configure the HTTPS MCP OAuth callback URL")
    if not config.get("client_id") and not config.get("dynamic_registration"):
        raise OAuthError("Configure the OAuth client ID")
    return {**config, "redirect_uri": redirect.geturl()}


def binding(config):
    from src.agent.runtime.store import fingerprint

    return fingerprint(config)


def cipher():
    from cryptography.fernet import Fernet

    value = os.getenv("TASI_MCP_OAUTH_KEY", "")
    if value:
        material = value.encode()
    elif os.getenv("TASI_MCP_OAUTH_MANAGED_KEY", "").lower() == "true":
        material = managed_key(Fernet.generate_key)
    else:
        raise OAuthError("Set TASI_MCP_OAUTH_KEY to enable encrypted OAuth storage")
    try:
        return Fernet(material)
    except ValueError as exc:
        raise OAuthError("Invalid MCP OAuth encryption key") from exc


def managed_key(generate):
    from src.agent.runtime.service import run_service

    try:
        directory = run_service.store().path.parent
        path = directory / "mcp-oauth.key"
        if not path.exists():
            with NamedTemporaryFile(dir=directory, delete=False) as stream:
                temporary = stream.name
                stream.write(generate())
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.link(temporary, path)
            except FileExistsError:
                pass  # Another API process initialized the same store.
            finally:
                os.unlink(temporary)
        if path.is_symlink() or path.is_junction():
            raise OAuthError("MCP OAuth key cannot be a link")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            permissions = os.fstat(stream.fileno()).st_mode
            if not stat.S_ISREG(permissions) or (os.name != "nt" and permissions & 0o077):
                raise OAuthError("MCP OAuth requires a private key file")
            return stream.read(128)
    except (OSError, ValueError) as exc:
        if isinstance(exc, OAuthError):
            raise
        raise OAuthError("Could not initialize MCP OAuth key storage") from exc


@contextmanager
def database():
    from src.agent.runtime.service import run_service

    directory = run_service.store().path.parent
    path = directory / "mcp-oauth.sqlite3"
    if path.is_symlink() or path.is_junction():
        raise OAuthError("OAuth storage cannot be a link")
    db = sqlite3.connect(path, timeout=20)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS flows (
                    state TEXT PRIMARY KEY,user TEXT NOT NULL,session TEXT NOT NULL,name TEXT NOT NULL,
                    binding TEXT NOT NULL,expires REAL NOT NULL,private BLOB NOT NULL);
                CREATE TABLE IF NOT EXISTS grants (
                    user TEXT NOT NULL,name TEXT NOT NULL,binding TEXT NOT NULL,identity TEXT NOT NULL,
                    private BLOB NOT NULL,PRIMARY KEY(user,name));
            """)
            yield db
    finally:
        db.close()


def seal(data):
    return cipher().encrypt(json.dumps(data).encode())


def unseal(value):
    from cryptography.fernet import InvalidToken

    try:
        return json.loads(cipher().decrypt(value))
    except InvalidToken as exc:
        raise OAuthError("OAuth data cannot be decrypted with the configured key") from exc


def request_json(method, url, **kwargs):
    try:
        with requests.request(method, url, timeout=(4, 8), allow_redirects=False, stream=True, **kwargs) as response:
            if response.status_code == 404 and method == "GET":
                return None
            if not 200 <= response.status_code < 300:
                raise OAuthError("The OAuth service rejected the request")
            data = response.raw.read(262145, decode_content=True)
            if len(data) > 262144:
                raise OAuthError("The OAuth service response is too large")
            if not data:
                return {}
            value = json.loads(data)
            if not isinstance(value, dict):
                raise OAuthError("Invalid OAuth service response")
            return value
    except (requests.RequestException, OSError, ValueError) as exc:
        if isinstance(exc, OAuthError):
            raise
        raise OAuthError("The OAuth service could not be reached or returned invalid data") from exc


def discovery(config):
    resource, issuer = https_url(config["url"]), https_url(config["issuer"])
    protected_url = urlunsplit((resource.scheme, resource.netloc, "/.well-known/oauth-protected-resource" + resource.path.rstrip("/"), "", ""))
    protected = request_json("GET", protected_url)
    if protected is None and resource.path.rstrip("/"):
        protected = request_json("GET", f"{resource.scheme}://{resource.netloc}/.well-known/oauth-protected-resource")
    if not protected or protected.get("resource") != config["url"] or config["issuer"] not in (protected.get("authorization_servers") or []):
        raise OAuthError("MCP protected resource metadata does not match the registered resource and issuer")
    origin = f"{issuer.scheme}://{issuer.netloc}"
    path = issuer.path.rstrip("/")
    metadata = request_json("GET", origin + "/.well-known/oauth-authorization-server" + path)
    if metadata is None:
        metadata = request_json("GET", origin + path + "/.well-known/openid-configuration")
    if not metadata or metadata.get("issuer") != config["issuer"] or "S256" not in (metadata.get("code_challenge_methods_supported") or []):
        raise OAuthError("Authorization server metadata must verify the issuer and S256 PKCE")
    endpoints = {}
    keys = ["authorization_endpoint", "token_endpoint"]
    if metadata.get("revocation_endpoint"):
        keys.append("revocation_endpoint")
    if config.get("dynamic_registration") and not config.get("client_id"):
        if "none" not in metadata.get("token_endpoint_auth_methods_supported", []):
            raise OAuthError("The OAuth service does not support public clients")
        keys.append("registration_endpoint")
    for key in keys:
        endpoint = https_url(metadata.get(key, ""))
        if endpoint.netloc != issuer.netloc:
            raise OAuthError("OAuth endpoints must use the registered issuer origin")
        endpoints[key] = endpoint.geturl()
    return endpoints


def registered_client(config, endpoints):
    if config.get("client_id"):
        return config["client_id"]
    value = request_json("POST", endpoints["registration_endpoint"], json={
        "client_name": "TASI Agents",
        "redirect_uris": [config["redirect_uri"]],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    }) or {}
    client_id = value.get("client_id")
    if (not isinstance(client_id, str) or not client_id or len(client_id) > 1024
            or value.get("token_endpoint_auth_method", "none") != "none"
            or value.get("redirect_uris", [config["redirect_uri"]]) != [config["redirect_uri"]]):
        raise OAuthError("The OAuth service did not register the requested public client")
    return client_id


def begin(user, session, name):
    config = profile(name)
    cipher()
    endpoints = discovery(config)
    client_id = registered_client(config, endpoints)
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    private = seal({"verifier": verifier, "endpoints": endpoints, "client_id": client_id})
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM flows WHERE expires<=? OR (user=? AND name=?)", (time.time(), user, name))
        db.execute("INSERT INTO flows VALUES(?,?,?,?,?,?,?)",
                   (hashlib.sha256(state.encode()).hexdigest(), user, session, name, binding(config), time.time() + 600, private))
    query = {
        "response_type": "code", "client_id": client_id, "redirect_uri": config["redirect_uri"],
        "state": state, "resource": config["url"], "code_challenge_method": "S256",
        "code_challenge": base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("="),
    }
    if config.get("scope"):
        query["scope"] = config["scope"]
    return endpoints["authorization_endpoint"] + "?" + urlencode(query)


def exchange(config, url, **fields):
    data = {"resource": config["url"], **fields}
    auth = (config["client_id"], config["client_secret"]) if config.get("client_secret") else None
    if not auth:
        data["client_id"] = config["client_id"]
    value = request_json("POST", url, data=data, auth=auth) or {}
    token = value.get("access_token")
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9._~+/=-]{1,16384}", token) or str(value.get("token_type", "")).casefold() != "bearer":
        raise OAuthError("The OAuth service did not issue a usable bearer token")
    try:
        lifetime = min(86400, max(1, int(value.get("expires_in", 3600))))
    except (TypeError, ValueError, OverflowError) as exc:
        raise OAuthError("Invalid OAuth token lifetime") from exc
    refresh = value.get("refresh_token")
    if refresh and (not isinstance(refresh, str) or len(refresh) > 16384):
        raise OAuthError("Invalid OAuth refresh token")
    return {"token": token, "refresh": refresh, "expires": time.time() + lifetime}


def complete(user, session, state, code):
    digest = hashlib.sha256(state.encode()).hexdigest()
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM flows WHERE state=? AND user=? AND session=? AND expires>?",
                         (digest, user, session, time.time())).fetchone()
        if row is None:
            raise OAuthError("Authorization expired or did not originate in this session")
        name = row["name"]
        config = profile(name)
        if row["binding"] != binding(config):
            raise OAuthError("The OAuth profile changed during authorization")
        payload = unseal(row["private"])
        endpoints = payload["endpoints"]
        client_id = payload.get("client_id") or config["client_id"]
        data = exchange({**config, "client_id": client_id}, endpoints["token_endpoint"], grant_type="authorization_code", code=code,
                        redirect_uri=config["redirect_uri"], code_verifier=payload["verifier"])
        db.execute("INSERT OR REPLACE INTO grants VALUES(?,?,?,?,?)",
                   (user, name, row["binding"], secrets.token_hex(16),
                    seal({**data, "endpoints": endpoints, "client_id": client_id})))
        db.execute("DELETE FROM flows WHERE state=?", (digest,))
    return name


def grants(user):
    try:
        cipher()
    except OAuthError:
        return {}
    with database() as db:
        rows = db.execute("SELECT name,binding,identity FROM grants WHERE user=?", (user,)).fetchall()
    active = {}
    for name, digest, identity in rows:
        try:
            if digest == binding(profile(name)):
                active[name] = identity
        except (OAuthError, KeyError):
            continue
    return active


def token_for(user, name, identity):
    config = profile(name)
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT private FROM grants WHERE user=? AND name=? AND binding=? AND identity=?",
                         (user, name, binding(config), identity)).fetchone()
        if not row:
            raise OAuthError("Connect this MCP account before using its tools")
        data = unseal(row[0])
        if data["expires"] > time.time() + 15:
            return data["token"]
        if not data.get("refresh"):
            raise OAuthError("MCP authorization expired. Connect the account again")
        # Serialize rotated refresh-token consumption across API processes.
        client_id = data.get("client_id") or config["client_id"]
        fresh = exchange({**config, "client_id": client_id}, data["endpoints"]["token_endpoint"],
                         grant_type="refresh_token", refresh_token=data["refresh"])
        fresh["refresh"] = fresh["refresh"] or data["refresh"]
        fresh["endpoints"] = data["endpoints"]
        fresh["client_id"] = client_id
        db.execute("UPDATE grants SET private=? WHERE user=? AND name=? AND identity=?", (seal(fresh), user, name, identity))
        return fresh["token"]


def disconnect(user, name):
    if name not in profiles():
        raise KeyError("OAuth profile not found")
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT binding,private FROM grants WHERE user=? AND name=?", (user, name)).fetchone()
        db.execute("DELETE FROM grants WHERE user=? AND name=?", (user, name))
        db.execute("DELETE FROM flows WHERE user=? AND name=?", (user, name))
    try:
        config = profile(name)
        if not row or row[0] != binding(config):
            return False
        data = unseal(row[1])
        endpoint = data["endpoints"].get("revocation_endpoint")
        if not endpoint:
            return False
        client_id = data.get("client_id") or config["client_id"]
        request_json("POST", endpoint, data={"token": data["refresh"] or data["token"], "client_id": client_id},
                     auth=(client_id, config["client_secret"]) if config.get("client_secret") else None)
    except OAuthError:
        return False
    return True


class OAuthClient:
    def __init__(self, user, name, identity):
        self.user = user
        self.identity = identity
        self._last_mcp_server_name = name
        self._last_mcp_server = {"url": profile(name)["url"], "oauth_grant": identity}

    @asynccontextmanager
    async def session(self):
        import httpx
        from mcp import ClientSession
        from mcp.client.streamable_http import streamable_http_client

        token = await asyncio.to_thread(token_for, self.user, self._last_mcp_server_name, self.identity)
        async with httpx.AsyncClient(headers={"Authorization": "Bearer " + token}, follow_redirects=False,
                                     timeout=httpx.Timeout(30, read=120)) as client:
            async with streamable_http_client(self._last_mcp_server["url"], http_client=client) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    yield session

    async def list_tools(self):
        async with self.session() as session:
            return (await session.list_tools()).tools

    async def call_tool(self, name, arguments):
        from src.agent.vm.routing import block_host_tools
        block_host_tools()
        async with self.session() as session:
            return await session.call_tool(name, arguments)
