"""Revocable, single-target web chat. A publication is never a login session."""
from __future__ import annotations

import hmac
import json
import re
import secrets
import time

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.requests import HTTPConnection

from src.agent.agents_manager import AgentsManager
from src.agent.vm.routing import is_local_qa, route_chat
from src.api import security
from src.common.messages import AppRequestMessage, Message

router = APIRouter()
PUBLISH_TTL = 30 * 86400
CONVERSATION_TTL = 86400
PREFIX = "chat:web:publication:"
ERROR_PREFIXES = ("Error processing response:", "LLM request failed:", "Workflow failed:", "Error generating summary:")


class Publication(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    agent_name: str = Field(min_length=1, max_length=255)


class VisitorMessage(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=16000)
    conversation: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


def _publication_id(owner, name):
    return security._digest(json.dumps([owner, name]))


def _token(key, record):
    # A repeat click can copy the same link without invalidating existing sites.
    signature = hmac.digest(bytes.fromhex(record["signing_key"]), key.encode(), "sha256")
    return f"web_{key}.{signature.hex()}"


def _config(owner, name):
    try:
        config = AgentsManager(user_id=owner).load_agent_config(name)
    except (ValueError, OSError) as exc:
        raise HTTPException(400, "Invalid agent") from exc
    if not config:
        raise HTTPException(404, "Agent not found")
    fingerprint = security._digest(json.dumps(config, sort_keys=True, default=str))
    return config, fingerprint


def _valid(record):
    if not record or record["expires_at"] <= time.time():
        return False
    user = security._users().get(record["user_id"])
    return user and hmac.compare_digest(record["password"], security._digest(user["password_hash"]))


@router.post("/publication")
def publish(target: Publication):
    owner = security.bind_user_id(None)
    name = target.agent_name
    config, fingerprint = _config(owner, name)
    kind = config.get("agent_class")
    if kind not in {"LoopAgent", "LiveAgent", "WorkflowAgent"} and not is_local_qa(
            config, AgentsManager._agentsDict.get(kind)):
        raise HTTPException(400, "This configuration does not support text chat")
    key = _publication_id(owner, name)
    db = security._db()
    record = db.get(PREFIX + key)
    if not _valid(record) or record["config"] != fingerprint:
        record = {"user_id": owner, "agent_name": name, "config": fingerprint,
                  "password": security._digest(security._users()[owner]["password_hash"]),
                  "expires_at": int(time.time()) + PUBLISH_TTL, "signing_key": secrets.token_hex(32)}
        if not db.set(PREFIX + key, record, ex=PUBLISH_TTL):
            raise HTTPException(503, "Publication storage unavailable")
    return {"token": _token(key, record), "expires_at": record["expires_at"],
            "name": config.get("name") or name}


@router.delete("/publication")
def revoke(target: Publication):
    key = _publication_id(security.bind_user_id(None), target.agent_name)
    db = security._db()
    db.delete(PREFIX + key)
    if db.get(PREFIX + key):
        raise HTTPException(503, "Could not revoke publication")
    return {"revoked": True}


def authenticate_embed(connection: HTTPConnection) -> dict:
    """Used exclusively for POST /chat/embed, including when routed to a worker."""
    token, cookie = security.request_token(connection)
    match = re.fullmatch(r"web_([0-9a-f]{64})\.[0-9a-f]{64}", token)
    denied = HTTPException(401, "Invalid or expired publication")
    if cookie or not match:
        raise denied
    key = match[1]
    record = security._db().get(PREFIX + key)
    if not record or not hmac.compare_digest(token, _token(key, record)) or not _valid(record):
        raise denied
    return {"role": "visitor", "user_id": record["user_id"], "agent_name": record["agent_name"],
            "publication": security._digest(token), "config": record["config"]}


def _web_config(config):
    # Never read the publisher's personal memory or implicitly fall back to kb_<owner>.
    args = dict(config.get("args") or {})
    config = {**config, "memory": False, "args": args}
    args["memory"] = False
    if config["agent_class"] == "RAGAgent":
        sources = (args, config, args.get("retrieval") or {}, config.get("retrieval") or {})
        if not any(src.get("kb_id") or src.get("kb_ids") for src in sources):
            args["kb_ids"] = []
    else:
        kb = config.get("kb_search") or args.get("kb_search") or {}
        ids = kb.get("kb_ids", config.get("kb_ids", args.get("kb_ids")))
        if not isinstance(ids, list):
            ids = [kb.get("kb_id") or config.get("kb_id") or args.get("kb_id")]
        if not any(isinstance(value, str) and value.strip() for value in ids):
            config["use_knowledge_base"] = False
    return config


def _events(app, request, conversation, chat_key):
    def line(**event):
        return json.dumps(event, ensure_ascii=False) + "\n"

    try:
        answer = []
        for frame in app.run():
            chunk = json.loads(frame)["chunk_message"]
            if chunk["chunk_type"] != "final_chunk" or chunk["data_type"] != "text":
                continue
            text = chunk["content"]
            if getattr(app, "run_error", "") or text.startswith(ERROR_PREFIXES):
                raise RuntimeError("Generation failed")
            if text:
                answer.append(text)
                yield line(text=text)
        if not answer or getattr(app, "run_error", ""):
            raise RuntimeError("Incomplete reply")
        history = request.history + [{"role": "user", "content": request.message.text},
                                     {"role": "assistant", "content": "".join(answer)[:16000]}]
        state = {"session_id": request.session_id, "history": history[-12:]}
        if not security._db().set(chat_key, state, ex=CONVERSATION_TTL):
            raise RuntimeError("Conversation storage unavailable")
        yield line(done=True, conversation=conversation)
    except Exception:
        # Do not forward provider exceptions, tool traces or internal identifiers.
        yield line(error="reply_failed")
    finally:
        app.close()


@router.post("/embed")
def chat(visitor: VisitorMessage):
    actor = security.current_user()
    if not actor or actor["role"] != "visitor":
        raise HTTPException(401, "Publication token required")
    db = security._db()
    rate = f"chat:web:rate:{actor['publication']}:{int(time.time()) // 60}"
    count = db.incr(rate)
    db.expire(rate, 120)
    if count > 60:
        raise HTTPException(429, "Too many messages", headers={"Retry-After": "60"})
    owner, name = actor["user_id"], actor["agent_name"]
    config, fingerprint = _config(owner, name)
    if fingerprint != actor["config"]:
        raise HTTPException(410, "Configuration changed. Publish again.")
    conversation = visitor.conversation or secrets.token_hex(32)
    chat_key = "chat:web:conversation:" + security._digest(actor["publication"] + conversation)
    state = db.get(chat_key) if visitor.conversation else {
        "session_id": "session_web_" + secrets.token_hex(24), "history": []}
    if not state:
        raise HTTPException(409, "Start a new conversation")
    request = AppRequestMessage(user_id=owner, agent_name=name, session_id=state["session_id"],
                                message=Message(text=visitor.message), history=state["history"])
    try:
        app = route_chat(request, resolved_config=_web_config(config))
    except Exception as exc:
        raise HTTPException(503, "Chat unavailable") from exc
    return StreamingResponse(_events(app, request, conversation, chat_key), media_type="application/x-ndjson",
                             headers={"X-Accel-Buffering": "no"})
