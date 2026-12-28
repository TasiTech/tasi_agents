from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
import logging
import secrets
from pydantic import BaseModel, Field

from src.agent import vm
from src.agent.tools import mcp_oauth
from src.agent.vm import mcp_catalog
from src.api.security import AuthorizedRoute, current_user


router = APIRouter(route_class=AuthorizedRoute)


class OAuthCallbackLogFilter(logging.Filter):
    def filter(self, record):
        if isinstance(record.args, tuple) and len(record.args) >= 3:
            path = record.args[2]
            if isinstance(path, str) and path.partition("?")[0].endswith("/agent/oauth/callback"):
                record.args = (*record.args[:2], path.partition("?")[0], *record.args[3:])
        return True


logging.getLogger("uvicorn.access").addFilter(OAuthCallbackLogFilter())


@router.get("/oauth")
def connections():
    user = current_user()["user_id"]
    saved = mcp_oauth.saved_services(user)
    config = {**saved, **mcp_oauth.profiles()}
    grants = mcp_oauth.grants(user)
    virtual = vm.required(user)
    issues = {}
    discovered = mcp_catalog.saved_tools(user, issues=issues) if grants and virtual else []
    result = []
    for name in sorted(config):
        connected = name in grants
        if name in mcp_oauth.KLING_PROFILES and not connected and name not in saved:
            continue
        try:
            mcp_oauth.profile(name, user)
            mcp_oauth.cipher()
            configured = True
        except mcp_oauth.OAuthError:
            configured = False
        entry = config[name] if isinstance(config[name], dict) else {}
        try:
            url = mcp_oauth.https_url(entry.get("url")).geturl()
        except mcp_oauth.OAuthError:
            url = ""
        tools = [tool.remote_name for tool in discovered if tool.mcp_server_name == name]
        result.append({
            "name": name, "label": entry.get("label", name), "url": url,
            "configured": configured, "connected": connected,
            "tools": tools, "discovery_required": virtual,
            "issue": issues.get(name, "sandbox" if connected and virtual and not tools else ""),
        })
    return {"connections": result}


@router.post("/oauth/{name}/start")
def start(name: str, request: Request):
    actor = current_user()
    try:
        url = mcp_oauth.begin(actor["user_id"], actor["csrf"], name, request.headers.get("origin"))
    except KeyError as exc:
        raise HTTPException(404, "MCP OAuth connection not found") from exc
    except mcp_oauth.OAuthError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"authorization_url": url}


@router.get("/oauth/callback")
def callback():
    # The cross-site navigation omits Strict cookies. Finish with a same-origin
    # request from this document, using the original TASI session and CSRF token.
    nonce = secrets.token_urlsafe(24)
    return HTMLResponse(f"""<!doctype html><meta charset="utf-8"><title>MCP OAuth</title>
<p id="status">正在完成 MCP 授权…</p>
<noscript>Enable JavaScript to finish sign-in. 请启用 JavaScript 后重试。</noscript>
<script nonce="{nonce}">
(async () => {{
  const status = document.getElementById("status");
  const params = new URLSearchParams(location.search);
  history.replaceState(null, "", location.pathname);
  const csrf = document.cookie.split("; ").find(item => item.startsWith("tasi_csrf="))?.slice(10);
  try {{
    if (!csrf || !params.get("state") || !params.get("code")) throw new Error();
    const response = await fetch(location.pathname, {{
      method: "POST", credentials: "same-origin",
      headers: {{ "Content-Type": "application/json", "X-CSRF-Token": csrf }},
      body: JSON.stringify({{ state: params.get("state"), code: params.get("code"), issuer: params.get("iss") }})
    }});
    if (!response.ok) throw new Error();
    status.textContent = "MCP 已授权。请关闭此页返回 TASI Agents。";
  }} catch {{
    status.textContent = "MCP 授权未完成。请返回 TASI Agents 重试。";
  }}
}})();
</script>""", headers={
        "Content-Security-Policy": f"default-src 'none'; script-src 'nonce-{nonce}'; connect-src 'self'; frame-ancestors 'none'",
        "Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
    })


class OAuthCallback(BaseModel):
    state: str = Field(min_length=1, max_length=128)
    code: str = Field(min_length=1, max_length=4096)
    issuer: str | None = Field(default=None, max_length=2048)


@router.post("/oauth/callback")
def finish(body: OAuthCallback):
    actor = current_user()
    try:
        name = mcp_oauth.complete(actor["user_id"], actor["csrf"], body.state, body.code, body.issuer)
    except (KeyError, mcp_oauth.OAuthError) as exc:
        raise HTTPException(400, "MCP authorization did not complete") from exc
    if vm.required(actor["user_id"]):
        try:
            mcp_catalog.refresh(actor["user_id"], {name})
        except (PermissionError, OSError, EOFError, RuntimeError, ValueError):
            pass  # Keep the grant so the user can retry discovery when execution is available.
    return {"connected": True}


@router.post("/oauth/{name}/discover")
def discover(name: str):
    user = current_user()["user_id"]
    if name not in mcp_oauth.grants(user):
        raise HTTPException(404, "Connect this MCP account first")
    try:
        mcp_catalog.refresh(user, {name})
    except (PermissionError, OSError, EOFError, RuntimeError, ValueError) as exc:
        raise HTTPException(503, "MCP discovery unavailable") from exc
    return {"checked": True}


@router.delete("/oauth/{name}")
def disconnect(name: str):
    try:
        revoked = mcp_oauth.disconnect(current_user()["user_id"], name)
    except KeyError as exc:
        raise HTTPException(404, "MCP OAuth connection not found") from exc
    return {"provider_revoked": revoked}
