"""Explicit team membership and a library of published resources."""
import json
import os
import re
import time
import uuid


TEAM_ID = re.compile(r"[a-f0-9]{32}")
KB_SHARE = re.compile(r"teamkb_([a-f0-9]{32})_([a-f0-9]{32})")


def backend():
    from src.api.sys_api.user_api import _get_user_db_client

    return _get_user_db_client()


def key(team, suffix=""):
    if not TEAM_ID.fullmatch(team):
        raise KeyError("Team not found")
    return "teams:v1:" + team + suffix


def index(user):
    return "teams:v1:user:" + user


def require_team(db, team, user, *, manage=False):
    value = db.get(key(team))
    if not isinstance(value, dict) or (value["owner"] != user and not db.hget(key(team, ":members"), user)):
        raise KeyError("Team not found")
    if manage and value["owner"] != user:
        raise PermissionError("Only the team owner can manage members")
    return value


def create(user, name):
    name = name.strip()
    if not name or len(name) > 100:
        raise ValueError("Team name must have 1 to 100 characters")
    db = backend()
    if len(db.smembers(index(user))) >= 64:
        raise ValueError("Team limit reached")
    team = uuid.uuid4().hex
    value = dict(id=team, name=name, owner=user)
    db.set(key(team), value)
    db.sadd(index(user), team)
    return value


def list_teams(user):
    db = backend()
    result = []
    for team in sorted(db.smembers(index(user))):
        try:
            result.append(require_team(db, team, user))
        except KeyError:
            continue
    return result


def change_member(team, actor, user, add):
    from src.api.sys_api.user_api import _read_user_store

    db = backend()
    value = require_team(db, team, actor, manage=True)
    members = key(team, ":members")
    if add:
        users = _read_user_store()["users"]
        if user not in users:
            user = next((account for account, entry in users.items() if entry.get("username") == user), "")
        if not user:
            raise KeyError("User not found")
        if user == value["owner"]:
            raise ValueError("The team owner is already a member")
        if db.hlen(members) >= 64 and not db.hget(members, user):
            raise ValueError("Team member limit reached")
        if len(db.smembers(index(user))) >= 64 and not db.hget(members, user):
            raise ValueError("This user has reached the team limit")
        db.hset(members, user, True)
        db.sadd(index(user), team)
    else:
        # Authoritative membership comes from the team, not this user's index.
        db.hdel(members, user)
        db.srem(index(user), team)


def details(team, actor):
    db = backend()
    value = require_team(db, team, actor)
    items = db.hgetall(key(team, ":items"))
    return {**value, "members": sorted({value["owner"], *db.hkeys(key(team, ":members"))}),
            "items": [{field: item[field] for field in ("id", "name", "kind", "owner", "created")}
                      for item in sorted(items.values(), key=lambda item: -item["created"])]}


def share(team, user, kind, name, version=None):
    from src.agent.catalog import Catalog, agent_snapshot
    from src.agent.agents_manager import AgentsManager

    db = backend()
    require_team(db, team, user)
    name = name.strip()
    Catalog.validate_identity("agent" if kind == "kb" else kind, name)
    if db.hlen(key(team, ":items")) >= 128:
        raise ValueError("Team library is full")
    item_id = uuid.uuid4().hex
    node = os.environ.get("TASI_EXECUTION_NODE_ID", "")
    if kind == "kb":
        from src.api.sys_api.kb_api import _require_kb_access

        if name.startswith("teamkb_"):
            raise ValueError("Only a knowledge base you own can be shared")
        _require_kb_access(user, name)
        item_id = f"teamkb_{team}_{item_id}"
        payload = {}
    elif kind == "agent":
        manager = AgentsManager(user)
        current = manager.load_agent_config(name)
        if not current:
            raise KeyError("Agent not found")
        payload = agent_snapshot(current)
        args = payload.pop("args", {})
        ref = payload.pop("prompt_ref", args.get("prompt_ref"))
        if ref:
            prompt = Catalog().get(user, "prompt", ref["name"], ref.get("version", "production"))
            payload["instruction"] = prompt["payload"]["text"]
        # A copy uses the receiving user's configured tools and knowledge bases.
        for field in ("kb_id", "kb_ids", "kb_search", "doc_ids", "sub_agents", "sub_agent_configs"):
            payload.pop(field, None)
        payload["args"] = {field: args[field] for field in ("temperature", "max_iterations", "reasoning_enabled") if field in args}
    elif kind == "prompt":
        source = Catalog().get(user, "prompt", name, version or "production")
        payload = {"text": source["payload"]["text"]}
    else:
        raise ValueError("Invalid resource type")
    if len(json.dumps(payload, ensure_ascii=False).encode()) > 1024 * 1024:
        raise ValueError("Shared resource exceeds 1 MiB")
    item = dict(id=item_id, kind=kind, name=name, owner=user, node=node, created=time.time())
    if kind != "kb":
        db.set(key(team, ":asset:" + item_id), payload)
    db.hset(key(team, ":items"), item_id, item)
    return item_id


def copy_resource(team, item_id, actor):
    from src.agent.catalog import Catalog
    from src.agent.agents_manager import AgentsManager

    db = backend()
    require_team(db, team, actor)
    item = db.hget(key(team, ":items"), item_id)
    if not item or item["kind"] == "kb":
        raise KeyError("Copyable resource not found")
    payload = db.get(key(team, ":asset:" + item_id))
    if not isinstance(payload, dict):
        raise KeyError("Shared resource not found")
    name = item["name"][:88] + "-" + uuid.uuid4().hex[:12]
    if item["kind"] == "prompt":
        Catalog().save(actor, "prompt", name, payload, publish=True)
    else:
        AgentsManager(actor).save_agent({**payload, "name": name}, name)
    return name


def remove_share(team, item_id, actor):
    db = backend()
    group = require_team(db, team, actor)
    item = db.hget(key(team, ":items"), item_id)
    if not item:
        raise KeyError("Share not found")
    if actor not in {group["owner"], item["owner"]}:
        raise PermissionError("Only the publisher or team owner can remove this share")
    db.hdel(key(team, ":items"), item_id)
    if item["kind"] != "kb":
        db.delete(key(team, ":asset:" + item_id))


def shared_knowledge(user, alias):
    match = KB_SHARE.fullmatch(alias)
    if not match:
        raise KeyError("Knowledge base not found")
    team = match[1]
    db = backend()
    require_team(db, team, user)
    item = db.hget(key(team, ":items"), alias)
    if not item or item["kind"] != "kb":
        raise KeyError("Knowledge base not found")
    # A former member's resource is inaccessible even if the share entry exists.
    require_team(db, team, item["owner"])
    return item


def knowledge_aliases(user):
    db = backend()
    result = []
    for team in list_teams(user):
        for item in db.hgetall(key(team["id"], ":items")).values():
            if item["kind"] == "kb":
                try:
                    shared_knowledge(user, item["id"])
                except KeyError:
                    continue
                result.append(item["id"])
    return result
