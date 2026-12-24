from fastapi import APIRouter, HTTPException
from pydantic import Field

from src.api.base_api import BaseRequest
from src.api.security import AuthorizedRoute, current_user
from src.api.settings_security import preserve_secrets
from src.agent.catalog import Catalog
from src.agent.agents_manager import AgentsManager
from src.agent.runtime.store import RunConflict

router = APIRouter(route_class=AuthorizedRoute)


def owner(user_id=""):
    actor = current_user()
    if not actor:
        raise HTTPException(401, "Authentication required")
    if user_id and user_id != actor["user_id"]:
        raise HTTPException(403, "Revisions belong to their owner")
    return actor["user_id"]


def invoke(function, *args):
    try:
        return function(*args)
    except KeyError as exc:
        raise HTTPException(404, "Revision not found") from exc
    except RunConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


class Draft(BaseRequest):
    payload: dict


class Publish(BaseRequest):
    version: int = Field(ge=1)
    expected_production: int | None = Field(default=None, ge=0)


def manager_for(user, name):
    manager = AgentsManager(user_id=user)
    manager._validate_agent_filename(name)
    return manager


@router.get("/prompts")
def prompts(user_id: str = ""):
    return {"prompts": Catalog().prompts(owner(user_id))}


@router.get("/revisions/{kind}/{name}")
def history(kind: str, name: str, user_id: str = ""):
    user = owner(user_id)
    catalog = Catalog()
    if kind == "agent":
        invoke(catalog.sync_agent, invoke(manager_for, user, name), name)
    return invoke(catalog.history, user, kind, name)


@router.get("/revisions/{kind}/{name}/{version}")
def revision(kind: str, name: str, version: int, user_id: str = ""):
    return invoke(Catalog().get, owner(user_id), kind, name, version)


@router.post("/revisions/{kind}/{name}")
def draft(kind: str, name: str, req: Draft):
    user = owner(req.user_id)
    if kind == "prompt":
        raise HTTPException(410, "Edit instructions in an Agent draft")
    payload = req.payload
    if kind == "agent":
        manager = invoke(manager_for, user, name)
        current = manager.load_agent_config(name) or {}
        payload = {**current, **preserve_secrets(payload, current), "name": name}
        if not manager._validate_agent(payload):
            raise HTTPException(400, "Invalid agent configuration")
    version = invoke(Catalog().save, user, kind, name, payload)
    return {"result_code": 0, "result_message": "Draft saved", "version": version}


@router.post("/revisions/{kind}/{name}/publish")
def publish(kind: str, name: str, req: Publish):
    user = owner(req.user_id)
    catalog = Catalog()
    if kind == "agent":
        invoke(catalog.publish_agent, invoke(manager_for, user, name), name, req.version, req.expected_production)
    elif kind == "prompt":
        raise HTTPException(410, "Publish instructions as part of the Agent version")
    else:
        raise HTTPException(400, "Invalid resource kind")
    return {"result_code": 0, "result_message": "Version published"}


class Rollback(BaseRequest):
    version: int = Field(ge=1)
    expected_production: int = Field(ge=1)


@router.post("/revisions/agent/{name}/rollback")
def rollback(name: str, req: Rollback):
    user = owner(req.user_id)
    if req.version >= req.expected_production:
        raise HTTPException(400, "Select a version older than the current production version")
    invoke(Catalog().publish_agent, invoke(manager_for, user, name), name, req.version, req.expected_production)
    return {"result_code": 0, "result_message": "Agent rolled back"}
