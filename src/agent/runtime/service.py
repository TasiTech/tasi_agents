from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import threading
import time
import uuid

from src.agent.sandbox.queue import process_alive
from src.common.messages import AppRequestMessage
from .models import RuntimeSettings
from .store import RunStore, TERMINAL, fingerprint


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

    def close(self):
        with self.lock:
            if self.app is not None and not self.closed:
                self.closed = True
                try:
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
                "worker_done": bool(row["worker_done"])}

    def start(self, request: AppRequestMessage, request_id=""):
        request_id = request_id or uuid.uuid4().hex
        if len(request_id) > 128:
            raise ValueError("Request ID is too long")
        request = request.model_copy(deep=True)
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
            thread = threading.Thread(target=self._work, args=(store, row, request, local, settings), daemon=True, name="agent-run")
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

    def _work(self, store, row, request, local, settings):
        user, run_id = row["user_id"], row["id"]
        def watch():
            cancelled = False
            while not local.stopped.wait(0.2):
                try:
                    current = store.get(user, run_id)
                    if time.time() - row["created"] > settings.max_run_seconds:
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
            # Lazy import keeps the runtime independent of the API import graph.
            from src.agent import vm
            if request.user_id != user:
                raise PermissionError("Background run owner mismatch")
            if vm.required(user):
                from src.agent.vm.routing import route_chat
                local.app = route_chat(request, run_id=run_id)
            else:
                from src.api.chat_api.interact_api.interact_chat_api import _get_app_instance
                local.app = _get_app_instance(request)
            local.app._background_usage_recorded = True
            # Also bind factories that merge/replace request args internally.
            if getattr(local.app, "agent", None) is not None:
                local.app.agent.args["_agent_run_id"] = run_id
            if store.get(user, run_id)["cancel"]:
                return
            for raw in local.app.run():
                if store.get(user, run_id)["cancel"]:
                    break
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8")
                for line in str(raw).splitlines():
                    if line.strip():
                        store.append(user, run_id, {"type": "chunk", "chunk": json.loads(line)}, settings)
            local.error = local.error or getattr(local.app, "run_error", "")
        except Exception as exc:
            local.error = str(exc)[:2000]
        finally:
            local.close()
            current = store.get(user, run_id)
            status = "failed" if local.error else "cancelled" if current["cancel"] else "completed"
            # End browser delivery promptly, but keep the capacity lease until the
            # listener has actually exited, even if its provider ignores cancel.
            store.state(user, run_id, status, local.error)
            store.append(user, run_id, {"type": "status", "status": status, "error": local.error}, settings, control=True)
            listener = getattr(local.app, "listener_thread", None)
            while listener is not None and listener.is_alive():
                listener.join(0.5)
            local.stopped.set()
            store.state(user, run_id, status, local.error, worker_done=True)
            with self.lock:
                self.live.pop(run_id, None)

    def get(self, user, run_id):
        store = self.store()
        self.recover(store)
        return self.public(store.get(user, run_id))

    def list(self, user, session):
        store = self.store()
        self.recover(store)
        return [self.public(row) for row in store.list(user, session)]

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

    def stream(self, user, run_id, after=0):
        store = self.store()
        store.get(user, run_id)
        cursor = max(0, int(after))
        heartbeat = time.monotonic()
        while True:
            events = store.events(user, run_id, cursor)
            for event in events:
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
