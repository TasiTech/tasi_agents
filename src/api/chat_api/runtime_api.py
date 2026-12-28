from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from src.api.security import AuthorizedRoute, bind_user_id, current_user, require_admin
from src.common.messages import AppRequestMessage
from src.api.base_api import BaseRequest
from src.agent.runtime.models import RunConcurrency, RuntimeSettings, UsageQuota
from src.agent.runtime.service import run_service
from src.agent.runtime.store import RunCapacity, RunConflict
from src.agent.runtime.policy import pending_approvals, decide, clear_grants
from src.agent.runtime.usage import save_quota, usage_rankings, usage_summary

router = APIRouter(route_class=AuthorizedRoute)


def owner(user_id=""):
    actor = current_user()
    if not actor:
        raise HTTPException(401, "Authentication required")
    if user_id and user_id != actor["user_id"]:
        raise HTTPException(403, "Run operations are restricted to their owner")
    return actor["user_id"]


def invoke(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except KeyError as exc:
        raise HTTPException(404, "Resource not found") from exc
    except RunConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except RunCapacity as exc:
        raise HTTPException(429, str(exc)) from exc
    except (ValueError, PermissionError) as exc:
        raise HTTPException(400, str(exc)) from exc


class StartRun(AppRequestMessage):
    client_request_id: str = Field(default="", max_length=128)


class FollowupMessage(BaseModel):
    client_request_id: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=1, max_length=16000)
    agent_name: str = Field(default="", max_length=256)


class Decision(BaseModel):
    decision: str


class RuntimePolicyRequest(BaseRequest):
    settings: RuntimeSettings


class RunConcurrencyRequest(BaseRequest):
    limits: RunConcurrency


class QuotaRequest(BaseRequest):
    quota: UsageQuota


@router.post("/runs")
def start_run(req: StartRun):
    user = owner(req.user_id)
    message = req.message
    if req.attachment_ids and (not message or not (message.text or "").strip() or message.audio):
        raise HTTPException(422, "Attachments require a text message")
    if req.queue_live_task and (
        not message or not (message.text or "").strip() or message.audio or message.image or message.images
    ):
        raise HTTPException(422, "A Live Agent task requires a text request")
    request = AppRequestMessage.model_validate(req.model_dump(exclude={"client_request_id"}))
    request.user_id = user
    return invoke(run_service.start, request, req.client_request_id, personalize=True)


@router.get("/runs")
def list_runs(session_id: str, user_id: str = ""):
    return {"runs": invoke(run_service.list, owner(user_id), session_id)}


@router.get("/runs/{run_id}")
def get_run(run_id: str, user_id: str = ""):
    return invoke(run_service.get, owner(user_id), run_id)


@router.get("/runs/{run_id}/events")
def events(run_id: str, user_id: str = "", after: int = Query(default=0, ge=0)):
    user = owner(user_id)
    invoke(run_service.get, user, run_id)
    return StreamingResponse(run_service.stream(user, run_id, after), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.post("/runs/{run_id}/cancel")
def cancel_run(run_id: str, user_id: str = ""):
    return invoke(run_service.cancel, owner(user_id), run_id)


@router.post("/runs/{run_id}/messages", status_code=202)
def add_run_message(run_id: str, req: FollowupMessage, user_id: str = ""):
    from src.agent.chat_routing import AUTO_AGENT, requested_name

    name = requested_name(req.agent_name)
    return invoke(run_service.add_followup, owner(user_id), run_id, req.client_request_id, req.text,
                  "" if name == AUTO_AGENT else name)


@router.post("/run_requests/{request_id}/cancel")
def cancel_request(request_id: str, user_id: str = ""):
    if len(request_id) > 128:
        raise HTTPException(400, "Request ID is too long")
    user = owner(user_id)
    run_id = invoke(run_service.store().cancel_request, user, request_id)
    if run_id:
        invoke(run_service.cancel, user, run_id)
    return {"cancelled": True}


@router.get("/approvals")
def approvals(session_id: str, user_id: str = ""):
    return {"approvals": invoke(pending_approvals, owner(user_id), session_id)}


@router.post("/approvals/{approval_id}/decision")
def decision(approval_id: str, req: Decision, user_id: str = ""):
    return invoke(decide, owner(user_id), approval_id, req.decision)


@router.delete("/tool_grants")
def revoke_grants(session_id: str, user_id: str = ""):
    invoke(clear_grants, owner(user_id), session_id)
    return {"cleared": True}


@router.get("/runtime_settings")
def runtime_settings():
    require_admin()
    return {"settings": run_service.settings().model_dump()}


@router.put("/runtime_settings")
def save_runtime_settings(req: RuntimePolicyRequest):
    require_admin()
    return {"settings": invoke(run_service.store().save_settings, req.settings)}


@router.patch("/runtime_settings/concurrency")
def save_run_concurrency(req: RunConcurrencyRequest):
    require_admin()
    return {"settings": invoke(run_service.store().save_concurrency, req.limits)}


def usage_user(user_id):
    user = bind_user_id(user_id)
    if user != current_user()["user_id"]:
        from src.api.sys_api.user_api import _read_user_store

        if user not in _read_user_store()["users"]:
            raise HTTPException(404, "User not found")
    return user


@router.get("/usage")
def user_usage(user_id: str = ""):
    user = usage_user(user_id)
    return usage_summary(run_service.store(), user)


@router.get("/usage/rankings")
def activity_rankings(period: Literal["today", "this_month"] = "this_month", limit: int = 5,
                      start_date: date | None = None, end_date: date | None = None):
    from src.api.sys_api.user_api import _read_user_store

    user = owner()
    admin = current_user()["role"] == "admin"
    if limit not in {5, 10, 20}:
        raise HTTPException(422, "Ranking limit must be 5, 10, or 20")
    if (start_date is None) != (end_date is None):
        raise HTTPException(422, "Provide both start_date and end_date")
    if start_date and end_date and not 0 <= (end_date - start_date).days < 366:
        raise HTTPException(422, "Choose an ordered date range of up to 366 days")
    result = usage_rankings(run_service.store(), None if admin else user, period, limit,
                            start_date=start_date, end_date=end_date)
    accounts = _read_user_store()["users"]
    for row in result["users"]:
        row["name"] = accounts.get(row["name"], {}).get("username") or row["name"]
    for row in result["knowledge_bases"]:
        owner_id = row.pop("owner")
        if admin:
            row["owner"] = accounts.get(owner_id, {}).get("username") or owner_id
    return result


@router.put("/usage/quota")
def update_usage_quota(req: QuotaRequest, user_id: str = ""):
    import os

    require_admin()
    user = usage_user(req.user_id)
    if os.getenv("TASI_EXECUTION_NODE_ID") and user_id != user:
        raise HTTPException(400, "Specify the same account in the quota URL and body")
    store = run_service.store()
    save_quota(store, user, req.quota)
    return usage_summary(store, user)
