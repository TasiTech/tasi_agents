"""Account-scoped OAuth for Streamable HTTP MCP services."""
import asyncio
import base64
from contextlib import ExitStack, asynccontextmanager, contextmanager
from functools import lru_cache
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import socket
import ssl
import stat
from tempfile import NamedTemporaryFile
import time
from urllib.parse import urlencode, urlsplit, urlunsplit

import requests
from urllib3 import HTTPSConnectionPool, ProxyManager, Timeout, make_headers
from urllib3.exceptions import HTTPError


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
    if any(ord(char) <= 32 or ord(char) == 127 for char in value) or "\\" in value:
        raise OAuthError("Invalid OAuth endpoint")
    try:
        url = urlsplit(value)
        if url.port == 0:
            raise ValueError()
    except ValueError as exc:
        raise OAuthError("Invalid OAuth endpoint") from exc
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


def saved_services(user):
    from src.agent.vm.mcp_catalog import _read

    servers = _read(user, "mcp_config.json").get("mcp_servers")
    if not isinstance(servers, dict):
        return {}
    result = {}
    for name, config in servers.items():
        if not isinstance(config, dict) or config.get("type", "streamable-http") != "streamable-http":
            continue
        if config.get("ssl_verify") == "insecure":
            continue
        try:
            resource = https_url(config.get("url")).geturl()
        except OAuthError:
            continue
        result[name] = {"label": name, "url": resource, "public_discovery": True, "dynamic_registration": True}
    return result


def callback_url(origin=None):
    deployed = os.getenv("TASI_MCP_OAUTH_REDIRECT_URI", "")
    if deployed:
        redirect = https_url(deployed)
        if redirect.path.endswith("/agent/oauth/callback"):
            return redirect.geturl()
    port = os.getenv("TASI_DEV_OAUTH_PORT", "")
    if not deployed and port.isascii() and port.isdecimal() and 0 < int(port) <= 65535:
        addresses = (f"http://localhost:{port}", f"http://127.0.0.1:{port}")
        return (origin if origin in addresses else addresses[1]) + "/api/agent/oauth/callback"
    raise OAuthError("Configure the HTTPS MCP OAuth callback URL")


def profile(name, user=None):
    config = profiles().get(name)
    if config is None and user:
        config = saved_services(user).get(name)
    if config is None:
        raise KeyError("OAuth profile not found")
    if not isinstance(config, dict):
        raise OAuthError("Invalid MCP OAuth profile")
    https_url(config.get("url"))
    if not config.get("public_discovery"):
        https_url(config.get("issuer"))
    if not config.get("client_id") and not config.get("dynamic_registration"):
        raise OAuthError("Configure the OAuth client ID")
    return {**config, "redirect_uri": callback_url()}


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
        path = managed_key_path(directory)
        if not path.exists():
            with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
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


def managed_key_path(directory):
    path = directory / "mcp-oauth.key"
    if not (os.getenv("TASI_DEV_OAUTH_PORT") and (os.getenv("WSL_DISTRO_NAME") or os.getenv("WSL_INTEROP"))
            and re.match(r"^/mnt/[a-zA-Z]/", str(directory.resolve()))):
        return path
    if path.is_symlink() or path.is_junction():
        raise OAuthError("MCP OAuth key cannot be a link")
    if path.exists() and not path.stat().st_mode & 0o077:
        return path

    # DrvFS without Linux metadata cannot enforce mode 0600 on a new key.
    deployment = hashlib.sha256(os.fsencode(directory.resolve())).hexdigest()
    private = Path.home() / ".local" / "state" / "tasi-agents" / "oauth" / deployment
    private.mkdir(parents=True, mode=0o700, exist_ok=True)
    info = private.stat()
    if private.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise OAuthError("MCP OAuth requires a private key directory")
    return private / path.name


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


def public_addresses(host, port):
    try:
        addresses = {ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)}
    except (OSError, ValueError) as exc:
        raise OAuthError("The OAuth service address could not be resolved") from exc
    if not addresses or any(not addr.is_global or addr.is_multicast or addr.is_reserved
                            or (addr.version == 6 and (addr.is_site_local or addr.sixtofour or addr.teredo))
                            for addr in addresses):
        raise OAuthError("OAuth discovery requires a public HTTPS address")
    return sorted(addresses, key=lambda addr: (addr.version, int(addr)))


def oauth_proxy(address, *, host, ssl_context):
    proxy = requests.utils.select_proxy(address, requests.utils.get_environ_proxies(address))
    if not proxy:
        return None
    try:
        parsed = urlsplit(proxy)
    except ValueError as exc:
        raise OAuthError("The configured OAuth proxy is invalid") from exc
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise OAuthError("The configured OAuth proxy must support HTTPS CONNECT")
    username, password = requests.utils.get_auth_from_url(proxy)
    proxy_headers = make_headers(proxy_basic_auth=f"{username}:{password}") if username or password else None
    return ProxyManager(proxy, proxy_headers=proxy_headers, use_forwarding_for_https=False,
                        ssl_context=ssl_context, server_hostname=host, assert_hostname=host)


def open_public_pools(origin, stack):
    url = https_url(origin)
    host = url.hostname.encode("idna").decode("ascii")
    port = url.port or 443
    addresses = public_addresses(host, port)
    context = ssl.create_default_context(cafile=requests.certs.where())
    proxy = oauth_proxy(origin, host=host, ssl_context=context)
    if proxy:
        stack.callback(proxy.clear)
        return [proxy.connection_from_host(str(ip), port, scheme="https") for ip in addresses[:4]]
    return [
        stack.enter_context(HTTPSConnectionPool(str(ip), port, ssl_context=context,
                                                server_hostname=host, assert_hostname=host))
        for ip in addresses[:4]
    ]


@contextmanager
def public_response(method, address, *, headers=None, data=None, json_body=None, auth=None, pools_for=None):
    url = https_url(address)
    origin = urlunsplit((url.scheme, url.netloc, "", "", ""))
    headers = {"Accept": "application/json", **(headers or {}), "Host": url.netloc}
    body = None
    if json_body is not None:
        body = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif data is not None:
        body = urlencode(data).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if auth:
        headers["Authorization"] = "Basic " + base64.b64encode(":".join(auth).encode()).decode()
    try:
        with ExitStack() as stack:
            pools = pools_for(origin) if pools_for else open_public_pools(origin, stack)
            for index, pool in enumerate(pools):
                try:
                    response = pool.urlopen(method, url.path or "/", body=body, headers=headers, redirect=False,
                                            retries=False, preload_content=False, timeout=Timeout(connect=4, read=8))
                except (HTTPError, OSError):
                    if method == "POST":
                        raise
                    continue
                if index:
                    pools.insert(0, pools.pop(index))
                try:
                    yield response
                finally:
                    response.close()
                    response.release_conn()
                return
            raise OAuthError("The OAuth service could not be reached")
    except (HTTPError, OSError, UnicodeError) as exc:
        raise OAuthError("The OAuth service could not be reached") from exc


def request_json(method, url, *, public=False, **kwargs):
    try:
        if public:
            response_context = public_response(method, url, json_body=kwargs.pop("json", None), **kwargs)
        else:
            response_context = requests.request(method, url, timeout=(4, 8), allow_redirects=False, stream=True, **kwargs)
        with response_context as response:
            status = response.status if public else response.status_code
            if status == 404 and method == "GET":
                return None
            if not 200 <= status < 300:
                raise OAuthError("The OAuth service rejected the request")
            data = (response if public else response.raw).read(262145, decode_content=True)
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


def request_for(config, method, url, *, pools_for=None, **kwargs):
    if config.get("public_discovery"):
        kwargs["public"] = True
        if pools_for:
            kwargs["pools_for"] = pools_for
    return request_json(method, url, **kwargs)


def protected_resource(config, resource, pools_for=None):
    advertised = {}
    if config.get("public_discovery"):
        try:
            with public_response("GET", resource.geturl(), headers={"Accept": "text/event-stream, application/json"},
                                 pools_for=pools_for) as response:
                challenge = response.headers.get("WWW-Authenticate", "")
                if response.status == 401 and challenge[:7].casefold() == "bearer ":
                    advertised = requests.utils.parse_dict_header(challenge[7:])
        except OAuthError:
            # Resource servers can expose well-known metadata even when the MCP transport is unavailable.
            pass
        if metadata_url := advertised.get("resource_metadata"):
            return request_for(config, "GET", https_url(metadata_url).geturl(), pools_for=pools_for), advertised.get("scope")

    protected_url = urlunsplit((resource.scheme, resource.netloc, "/.well-known/oauth-protected-resource" + resource.path.rstrip("/"), "", ""))
    protected = request_for(config, "GET", protected_url, pools_for=pools_for)
    if protected is None and resource.path.rstrip("/"):
        protected = request_for(config, "GET", f"{resource.scheme}://{resource.netloc}/.well-known/oauth-protected-resource",
                                pools_for=pools_for)
    return protected, advertised.get("scope")


def discovery(config, pools_for=None):
    resource = https_url(config["url"])
    protected, scope = protected_resource(config, resource, pools_for=pools_for)
    issuers = (protected or {}).get("authorization_servers")
    if not protected or protected.get("resource") != config["url"] or not isinstance(issuers, list) or not issuers:
        raise OAuthError("MCP protected resource metadata does not match the registered resource and issuer")
    issuer_url = config.get("issuer") or issuers[0]
    if issuer_url not in issuers:
        raise OAuthError("MCP protected resource metadata does not match the registered resource and issuer")
    issuer = https_url(issuer_url)
    origin = f"{issuer.scheme}://{issuer.netloc}"
    path = issuer.path.rstrip("/")
    metadata = request_for(config, "GET", origin + "/.well-known/oauth-authorization-server" + path, pools_for=pools_for)
    if metadata is None:
        metadata = request_for(config, "GET", origin + path + "/.well-known/openid-configuration", pools_for=pools_for)
    if not metadata or metadata.get("issuer") != issuer_url or "S256" not in (metadata.get("code_challenge_methods_supported") or []):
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
    if config.get("public_discovery"):
        public_addresses(issuer.hostname, issuer.port or 443)
    scopes = protected.get("scopes_supported")
    if not scope and isinstance(scopes, list) and all(isinstance(item, str) for item in scopes):
        scope = " ".join(scopes)
    return endpoints, issuer_url, config.get("scope") or scope, metadata.get("authorization_response_iss_parameter_supported") is True


def registered_client(config, endpoints, pools_for=None):
    if config.get("client_id"):
        return config["client_id"]
    registration = {
        "client_name": "TASI Agents",
        "redirect_uris": [config["redirect_uri"]],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
    }
    if config.get("scope"):
        registration["scope"] = config["scope"]
    value = request_for(config, "POST", endpoints["registration_endpoint"], json=registration, pools_for=pools_for) or {}
    client_id = value.get("client_id")
    if (not isinstance(client_id, str) or not client_id or len(client_id) > 1024
            or value.get("token_endpoint_auth_method", "none") != "none"
            or value.get("redirect_uris", [config["redirect_uri"]]) != [config["redirect_uri"]]):
        raise OAuthError("The OAuth service did not register the requested public client")
    return client_id


def begin(user, session, name, origin=None):
    config = profile(name, user)
    redirect = callback_url(origin)
    cipher()
    with ExitStack() as connections:
        # Share verified transport connections for this authorization attempt only.
        @lru_cache(maxsize=8)
        def pools_for(origin):
            return open_public_pools(origin, connections)

        endpoints, issuer, scope, requires_issuer = discovery(config, pools_for=pools_for)
        client_id = registered_client({**config, "redirect_uri": redirect, "scope": scope}, endpoints, pools_for=pools_for)
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    private = seal({"verifier": verifier, "endpoints": endpoints, "client_id": client_id,
                    "redirect_uri": redirect, "issuer": issuer, "requires_issuer": requires_issuer})
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM flows WHERE expires<=? OR (user=? AND name=?)", (time.time(), user, name))
        db.execute("INSERT INTO flows VALUES(?,?,?,?,?,?,?)",
                   (hashlib.sha256(state.encode()).hexdigest(), user, session, name, binding(config), time.time() + 600, private))
    query = {
        "response_type": "code", "client_id": client_id, "redirect_uri": redirect,
        "state": state, "resource": config["url"], "code_challenge_method": "S256",
        "code_challenge": base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("="),
    }
    if scope:
        query["scope"] = scope
    return endpoints["authorization_endpoint"] + "?" + urlencode(query)


def exchange(config, url, **fields):
    data = {"resource": config["url"], **fields}
    auth = (config["client_id"], config["client_secret"]) if config.get("client_secret") else None
    if not auth:
        data["client_id"] = config["client_id"]
    value = request_for(config, "POST", url, data=data, auth=auth) or {}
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


def complete(user, session, state, code, issuer=None):
    digest = hashlib.sha256(state.encode()).hexdigest()
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM flows WHERE state=? AND user=? AND session=? AND expires>?",
                         (digest, user, session, time.time())).fetchone()
        if row is None:
            raise OAuthError("Authorization expired or did not originate in this session")
        name = row["name"]
        config = profile(name, user)
        if row["binding"] != binding(config):
            raise OAuthError("The OAuth profile changed during authorization")
        payload = unseal(row["private"])
        expected_issuer = payload.get("issuer") or config.get("issuer")
        if (issuer or payload.get("requires_issuer")) and issuer != expected_issuer:
            raise OAuthError("The OAuth callback issuer did not match the authorization request")
        endpoints = payload["endpoints"]
        client_id = payload.get("client_id") or config["client_id"]
        data = exchange({**config, "client_id": client_id}, endpoints["token_endpoint"], grant_type="authorization_code", code=code,
                        redirect_uri=payload.get("redirect_uri") or config["redirect_uri"], code_verifier=payload["verifier"])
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
            if digest == binding(profile(name, user)):
                active[name] = identity
        except (OAuthError, KeyError):
            continue
    return active


def token_for(user, name, identity):
    config = profile(name, user)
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
    if name not in profiles() and name not in saved_services(user):
        raise KeyError("OAuth profile not found")
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT binding,private FROM grants WHERE user=? AND name=?", (user, name)).fetchone()
        db.execute("DELETE FROM grants WHERE user=? AND name=?", (user, name))
        db.execute("DELETE FROM flows WHERE user=? AND name=?", (user, name))
    try:
        config = profile(name, user)
        if not row or row[0] != binding(config):
            return False
        data = unseal(row[1])
        endpoint = data["endpoints"].get("revocation_endpoint")
        if not endpoint:
            return False
        client_id = data.get("client_id") or config["client_id"]
        request_for(config, "POST", endpoint, data={"token": data["refresh"] or data["token"], "client_id": client_id},
                     auth=(client_id, config["client_secret"]) if config.get("client_secret") else None)
    except OAuthError:
        return False
    return True


class OAuthClient:
    def __init__(self, user, name, identity):
        self.user = user
        self.identity = identity
        self._last_mcp_server_name = name
        config = profile(name, user)
        self._last_mcp_server = {"url": config["url"], "oauth_grant": identity}
        self.public_discovery = config.get("public_discovery", False)

    @asynccontextmanager
    async def session(self):
        import httpx
        from mcp import ClientSession
        from mcp.client.streamable_http import streamable_http_client

        token = await asyncio.to_thread(token_for, self.user, self._last_mcp_server_name, self.identity)
        options = {"transport": public_mcp_transport()} if self.public_discovery else {}
        async with httpx.AsyncClient(headers={"Authorization": "Bearer " + token}, follow_redirects=False,
                                     timeout=httpx.Timeout(30, read=120), **options) as client:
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


def public_mcp_transport():
    import httpx

    class PublicTransport(httpx.AsyncHTTPTransport):
        async def handle_async_request(self, request):
            url = https_url(str(request.url))
            host = request.url.raw_host.decode("ascii")
            addresses = await asyncio.to_thread(public_addresses, host, url.port or 443)
            pinned = httpx.Request(
                request.method, request.url.copy_with(host=str(addresses[0])), headers=request.headers,
                stream=request.stream, extensions={**request.extensions, "sni_hostname": host},
            )
            return await super().handle_async_request(pinned)

    return PublicTransport(trust_env=False)
