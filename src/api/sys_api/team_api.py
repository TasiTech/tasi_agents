from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.api.security import AuthorizedRoute, current_user
from src.common import teams


router = APIRouter(route_class=AuthorizedRoute)


class CreateTeam(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class ShareResource(BaseModel):
    kind: Literal["agent", "prompt", "kb"]
    name: str = Field(min_length=1, max_length=128)
    version: int | None = Field(default=None, ge=1)


def user():
    return current_user()["user_id"]


def perform(function, *args):
    try:
        return function(*args)
    except KeyError as exc:
        raise HTTPException(404, "Team or resource not found") from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("")
def list_teams():
    return {"teams": teams.list_teams(user())}


@router.post("")
def create_team(req: CreateTeam):
    return perform(teams.create, user(), req.name)


@router.get("/{team}")
def team_details(team: str):
    return perform(teams.details, team, user())


@router.put("/{team}/members/{account}")
def add_member(team: str, account: str):
    perform(teams.change_member, team, user(), account, True)
    return {"ok": True}


@router.delete("/{team}/members/{account}")
def remove_member(team: str, account: str):
    perform(teams.change_member, team, user(), account, False)
    return {"ok": True}


@router.post("/{team}/shares")
def share(team: str, req: ShareResource):
    return {"id": perform(teams.share, team, user(), req.kind, req.name, req.version)}


@router.post("/{team}/shares/{item}/copy")
def copy_resource(team: str, item: str):
    return {"name": perform(teams.copy_resource, team, item, user())}


@router.delete("/{team}/shares/{item}")
def remove_share(team: str, item: str):
    perform(teams.remove_share, team, item, user())
    return {"ok": True}
