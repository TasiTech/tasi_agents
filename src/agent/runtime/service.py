from dataclasses import dataclass, field
from datetime import datetime
import json
import os
from pathlib import Path
import threading
import time
import uuid

from src.agent.sandbox.queue import process_alive
from src.agent.chat_routing import AUTO_AGENT, requested_name
from src.common.messages import AppRequestMessage
from .models import RuntimeSettings
from .store import RunStore, TERMINAL, fingerprint
from .steering import RunSteering, bind_steering


@dataclass
class LiveRun:
    user_id: str
    run_id: str
    app: object = None
    thread: threading.Thread | None = None
    stopped: threading.Event = field(default_factory=threading.Event)
    lock: threading.RLock = field(default_factory=threading.RLock)
    closed: bool = False
    error: str = ""
    steering: RunSteering | None = None

    def close(self):
        with self.lock:
            if self.app is not None and not self.closed:
                self.closed = True
                try:
                    if self.steering:
                        self.steering.stop()
                    self.app.close()
                except Exception as exc:
                    self.error = self.error or str(exc)[:2000]


class RunService:
    def __init__(self):
        self.live: dict[str, LiveRun] = {}
        self.lock = threading.RLock()

    @staticmethod
    def path():
        from src.agent.tools.workspace_paths import get_workspace_base_path
        base = get_workspace_base_path()
        if base is None:
            raise ValueError("Configure workspace.base_path for background runs")
        directory = base / ".agent-control"
        if directory.is_symlink() or directory.is_junction():
            raise ValueError("Agent control storage cannot be a link")
        path = directory / "runs.sqlite3"
        if path.is_symlink():
            raise ValueError("Agent run store cannot be a link")
        return path

    def store(self):
        path = self.path()
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        if os.name != "nt":
            path.parent.chmod(0o700)
        return RunStore(path)

    def settings(self):
        try:
            path = self.path()
        except ValueError:
            return RuntimeSettings()
        return self.store().settings() if path.exists() else RuntimeSettings()

    def recover(self, store):
        for row in store.stale():
            if not process_alive(row["pid"]):
                store.cancel(row["user_id"], row["id"])
                try:
                    self._cancel_sandboxes(row)
                except Exception:
                    pass  # Sandbox admission remains fenced until its own reaper succeeds.
                store.state(row["user_id"], row["id"], "interrupted", "Execution process exited; the run was not replayed", worker_done=True)

    @staticmethod
    def public(row):
        return {**{key: row[key] for key in ("id", "user_id", "session_id", "agent_name", "status", "created", "updated", "last_event", "error")},
                "history_started_at": datetime.fromtimestamp(row["created"]).isoformat(),
                "worker_done": bool(row["worker_done"])}

    def start(self, request: AppRequestMessage, request_id="", *, personalize=False):
        request_id = request_id or uuid.uuid4().hex
        if len(request_id) > 128:
            raise ValueError("Request ID is too long")
        request = request.model_copy(deep=True)
        request.agent_name = requested_name(request.agent_name)
        request.session_id = request.session_id.strip() or "session_" + fingerprint([request.user_id, request_id])[:32]
        request.agent_args = dict(request.agent_args or {})
        request.agent_args.pop("_agent_run_id", None)
        store = self.store()
        self.recover(store)
        store.prune()
        settings = store.settings()
        row, created = store.create(request, request_id, settings)
        if created:
            request.agent_args["_agent_run_id"] = row["id"]
            local = LiveRun(request.user_id, row["id"])
            thread = threading.Thread(target=self._work, args=(store, row, request, local, settings, personalize),
                                      daemon=True, name="agent-run")
            local.thread = thread
            with self.lock:
                self.live[row["id"]] = local
            try:
                thread.start()
            except Exception:
                store.state(request.user_id, row["id"], "failed", "Could not start run worker", worker_done=True)
                raise
        return self.public(row)

    def _cancel_sandboxes(self, row):
        from src.agent import vm
        if vm.required(row["user_id"]):
            # The VM channel owns cancellation. Do not open legacy host queues.
            return
        from src.agent.sandbox import sandbox_service
        from src.agent.tools.workspace_paths import get_workspace_base_path
        path = get_workspace_base_path() / ".sandbox-control" / "executions.sqlite3"
        if not path.exists():
            return
        queue = sandbox_service.execution_queue()
        sandbox_service.recover_queue(queue)
        for job in queue.active():
            if job.get("run_id") == row["id"] and job["user_id"] == row["user_id"]:
                sandbox_service.cancel(row["user_id"], job["id"])

    def _work(self, store, row, request, local, settings, personalize):
        user, run_id = row["user_id"], row["id"]
        def watch():
            cancelled = False
            while not local.stopped.wait(0.2):
                try:
                    current = store.get(user, run_id)
                    if current["status"] not in TERMINAL and time.time() - row["created"] > settings.max_run_seconds:
                        local.error = "Background run exceeded its time limit"
                        store.cancel(user, run_id)
                        current["cancel"] = 1
                    if current["cancel"]:
                        if not cancelled:
                            self._cancel_sandboxes(row)
                            cancelled = True
                        local.close()
                except Exception:
                    local.error = "Background run control became unavailable"
                    local.close()
        watcher = threading.Thread(target=watch, daemon=True, name="agent-run-control")
        watcher.start()
        try:
            if request.user_id != user:
                raise PermissionError("Background run owner mismatch")
            if not store.get(user, run_id)["cancel"]:
                self._run_turn(store, request, local, settings, personalize)
        except Exception as exc:
            local.error = str(exc)[:2000]
        finally:
            local.close()
            current = store.get(user, run_id)
            status = "failed" if local.error else "cancelled" if current["cancel"] else "completed"
            # End browser delivery promptly, but keep the capacity lease until the
            # listener exits. Publish the last event before the stream can close.
            store.append(user, run_id, {"type": "status", "status": status, "error": local.error}, settings, control=True)
            store.state(user, run_id, status, local.error)
            self._wait_for_listener(local)
            if local.steering:
                local.steering.wait()
            local.stopped.set()
            store.state(user, run_id, status, local.error, worker_done=True)
            with self.lock:
                self.live.pop(run_id, None)

    def _run_turn(self, store, request, local, settings, personalize):
        from src.agent import vm

        user, run_id = local.user_id, local.run_id
        sandbox_required = vm.required(user)
        attachments = []
        if request.attachment_ids:
            from fastapi import HTTPException
            from src.common.history import load_history_records
            from src.common.session_documents import SESSION_CONTEXT_RECORD_TYPE, bind_local_chat_attachments

            try:
                if sandbox_required:
                    from src.agent.vm.attachments import bind_session
                    vm.authorize(user)
                    _, attachments = bind_session(user, request.session_id, request.attachment_ids)
                else:
                    attachments = bind_local_chat_attachments(user, request.session_id, request.attachment_ids)
            except (HTTPException, OSError, ValueError) as exc:
                raise ValueError("Could not attach files to this conversation") from exc
            recent = load_history_records(user_id=user, session_id=request.session_id, limit=1)
            if recent and recent[0].get("type") == SESSION_CONTEXT_RECORD_TYPE:
                context_ids = (recent[0].get("extra") or {}).get("doc_ids")
                if isinstance(context_ids, list) and any(doc_id in context_ids for doc_id in request.attachment_ids):
                    request.history = [*(request.history or []), recent[0]]
        if sandbox_required or request.agent_name == AUTO_AGENT:
            from src.agent.vm.routing import route_chat
            app = route_chat(request, run_id=run_id)
        else:
            from src.api.chat_api.interact_api.interact_chat_api import _get_app_instance
            app = _get_app_instance(request)
        if attachments:
            app.input_attachments = attachments
        app.personalize = personalize and not request.queue_live_task
        with local.lock:
            local.app = app
            local.closed = False
            if not request.queue_live_task:
                local.steering = RunSteering(store, user, run_id)
                bind_steering(app, local.steering)
        app._background_usage_recorded = True
        if getattr(app, "agent", None) is not None:
            app.agent.args["_agent_run_id"] = run_id
        if store.get(user, run_id)["cancel"]:
            return
        selected = getattr(app, "agent_name", request.agent_name)
        store.assign_agent(user, run_id, selected)
        for raw in app.run():
            if store.get(user, run_id)["cancel"]:
                break
            if selected == AUTO_AGENT and getattr(app, "agent_name", AUTO_AGENT) != AUTO_AGENT:
                selected = app.agent_name
                store.assign_agent(user, run_id, selected)
            if isinstance(raw, bytes):
                raw = raw.decode("utf-8")
            for line in str(raw).splitlines():
                if line.strip():
                    store.append(user, run_id, {"type": "chunk", "chunk": json.loads(line)}, settings)
        local.error = local.error or getattr(app, "run_error", "")
        local.close()

    @staticmethod
    def _wait_for_listener(local):
        listener = getattr(local.app, "listener_thread", None)
        while listener is not None and listener.is_alive():
            listener.join(0.5)

    def get(self, user, run_id):
        store = self.store()
        self.recover(store)
        return self.public(store.get(user, run_id))

    def list(self, user, session):
        store = self.store()
        self.recover(store)
        return [{**self.public(row), "pending_followups": store.pending_followups(user, row["id"])}
                if index == 0 else self.public(row) for index, row in enumerate(store.list(user, session))]

    def add_followup(self, user, run_id, request_id, text, agent_name):
        text = text.strip()
        if not text:
            raise ValueError("Enter a follow-up message")
        store = self.store()
        store.enqueue_followup(user, run_id, request_id, text, agent_name)
        with self.lock:
            local = self.live.get(run_id)
        if local and local.steering:
            local.steering.notify()
        return {"id": request_id, "accepted": True}

    def cancel(self, user, run_id, actor=None):
        store = self.store()
        row = store.get(user, run_id)
        store.cancel(user, run_id, actor)
        if not row["worker_done"]:
            self._cancel_sandboxes(row)
        with self.lock:
            local = self.live.get(run_id)
        if local:
            local.close()
        return self.public(store.get(user, run_id))

    def stream(self, user, run_id, after=0, *, stopped=None):
        store = self.store()
        store.get(user, run_id)
        cursor = max(0, int(after))
        heartbeat = time.monotonic()
        while stopped is None or not stopped():
            events = store.events(user, run_id, cursor)
            for event in events:
                if stopped is not None and stopped():
                    return
                cursor = event["seq"]
                yield encoded_line(event)
            row = store.get(user, run_id)
            if row["status"] in TERMINAL and cursor >= row["last_event"]:
                return
            if time.monotonic() - heartbeat > 10:
                yield "\n"
                heartbeat = time.monotonic()
                self.recover(store)
            time.sleep(0.1)

    def shutdown(self):
        with self.lock:
            active = list(self.live.values())
        for local in active:
            self.cancel(local.user_id, local.run_id)


def encoded_line(value):
    return json.dumps(value, ensure_ascii=False) + "\n"


run_service = RunService()
