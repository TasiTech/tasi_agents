import json
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from src.agent.runtime import audit
from src.agent.runtime.service import run_service
from src.agent.sandbox import sandbox_service
from src.api.security import AuthorizedRoute, current_user, require_admin


router = APIRouter(route_class=AuthorizedRoute)


@router.get("/task_nodes")
def task_nodes():
    from src.api.execution_nodes import configured_nodes

    require_admin()
    return {"nodes": sorted(configured_nodes())}


def sandbox_queue():
    path = run_service.path().parent.parent / ".sandbox-control" / "executions.sqlite3"
    return sandbox_service.execution_queue() if path.is_file() else None


@router.get("/task_monitor")
def list_tasks(kind: Literal["run", "sandbox"] = "run", status: str = "", account: str = "",
               offset: int = Query(0, ge=0, le=10_000), limit: int = Query(40, ge=1, le=100)):
    require_admin()
    store = run_service.store() if kind == "run" else sandbox_queue()
    if not store:
        return {"items": [], "total": 0}
    if kind == "run":
        run_service.recover(store)
        query = "SELECT id,user_id,agent_name,status,created,updated AS ended,NULL AS started,error FROM runs"
    else:
        sandbox_service.recover_queue(store)
        query = "SELECT id,user_id,'' AS agent_name,status,created,finished AS ended,started,result AS error FROM jobs"
    filters = " WHERE (?='' OR status=?) AND (?='' OR user_id=?)"
    args = (status, status, account, account)
    with store.connect() as db:
        count = db.execute(f"SELECT COUNT(*) FROM ({query}{filters}) AS matching", args).fetchone()[0]
        rows = db.execute(query + filters + " ORDER BY created DESC,id DESC LIMIT ? OFFSET ?", (*args, limit, offset)).fetchall()
    items = []
    for task_id, user, agent, state, created, ended, started, error in rows:
        failure = ""
        if kind == "sandbox" and error:
            outcome = json.loads(error)
            error = outcome.get("error", "")
            if state == "failed" and not error and outcome.get("returncode") not in {None, 0}:
                failure = "nonzero_exit"
        items.append(dict(id=task_id, user_id=user, agent_name=agent, status=state,
                          created=created, ended=ended, started=started, failure=failure or audit.failure_category(error)))
    return {"items": items, "total": count}


@router.get("/task_monitor/{task_id}/audit")
def task_audit(task_id: str, before: int = Query(2**63 - 1, ge=1, le=2**63 - 1), limit: int = Query(50, ge=1, le=100)):
    require_admin()
    return {"events": audit.entries(run_service.store(), task_id, before, limit)}


@router.get("/task_monitor/tool_stats")
def tool_stats(account: str = Query("", max_length=128)):
    require_admin()
    return {"items": audit.tool_stats(run_service.store(), account=account)}


@router.post("/task_monitor/{task_id}/cancel")
def cancel_task(task_id: str):
    require_admin()
    actor = current_user()["user_id"]
    if task_id.startswith("run-"):
        with run_service.store().connect() as db:
            row = db.execute("SELECT user_id FROM runs WHERE id=?", (task_id,)).fetchone()
        if row:
            run_service.cancel(row[0], task_id, actor)
            return {"ok": True}
    if task_id.startswith("sbx-"):
        queue = sandbox_queue()
        if queue:
            with queue.connect() as db:
                row = db.execute("SELECT user_id,status,run_id FROM jobs WHERE id=?", (task_id,)).fetchone()
            if row:
                if row[1] in {"queued", "running"}:
                    sandbox_service.cancel(row[0], task_id)
                    audit.record(actor, row[0], task_id, "sandbox_cancel_requested")
                    if row[2]:
                        audit.record(actor, row[0], row[2], "sandbox_cancel_requested", task_id)
                return {"ok": True}
    raise HTTPException(404, "Task not found")
