import sqlite3
from typing import Annotated

from fastapi import HTTPException, Query
from pydantic import BaseModel, Field, StringConstraints

from src.api.security import bind_user_id
from src.common import conversation_projects as projects


class ProjectName(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class ProjectSession(BaseModel):
    project_id: str = Field(min_length=1, max_length=64)


class MoveConversation(BaseModel):
    session_id: str = Field(min_length=1, max_length=256, pattern=r"\S")
    project_id: str | None = Field(max_length=64)
    allow_draft: bool = False


def _save(name, project_id=None):
    try:
        return projects.save_project(bind_user_id(None, self_only=True), name, project_id)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, "A project with that name already exists") from exc
    except KeyError as exc:
        raise HTTPException(404, "Project not found") from exc


def list_projects():
    return {"projects": projects.list_projects(bind_user_id(None, self_only=True))}


def create_project(req: ProjectName):
    return _save(req.name)


def rename_project(project_id: str, req: ProjectName):
    return _save(req.name, project_id)


def delete_project(project_id: str):
    try:
        projects.delete_project(bind_user_id(None, self_only=True), project_id)
    except KeyError as exc:
        raise HTTPException(404, "Project not found") from exc
    return {"ok": True}


def new_project_session(req: ProjectSession):
    try:
        return {"session_id": projects.new_project_session(bind_user_id(None, self_only=True), req.project_id)}
    except KeyError as exc:
        raise HTTPException(404, "Project not found") from exc


def get_session_project(session_id: Annotated[str, Query(min_length=1, max_length=256)]):
    return {"project_id": projects.session_project(bind_user_id(None, self_only=True), session_id)}


def move_session(req: MoveConversation):
    try:
        projects.move_session(bind_user_id(None, self_only=True), req.session_id, req.project_id,
                              allow_draft=req.allow_draft)
    except KeyError as exc:
        raise HTTPException(404, "Conversation or project not found") from exc
    return {"project_id": req.project_id}
