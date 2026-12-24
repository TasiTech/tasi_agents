from __future__ import annotations

import os
import hashlib
import json
import re
import signal
import shutil
import subprocess
import sys
import threading
import time
import uuid
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path

from . import docker_backend, native
from .models import SandboxSettings
from .seccomp import process_filter
from .context import current_context, SandboxContext
from .queue import ExecutionQueue, TERMINAL, process_alive
from .files import WorkspaceFiles
from .docker_backend import instance_workspace
from .image_store import ImageStore

SETTINGS_KEY = "system:sandbox:settings"


def _db():
    from src.common.data_base import database_client
    return database_client


@dataclass
class ExecutionJob:
    id: str
    user_id: str
    mode: str
    limit: int
    created: float = field(default_factory=time.time)
    done: threading.Event = field(default_factory=threading.Event)
    cancel_requested: threading.Event = field(default_factory=threading.Event)
    cancelled: bool = False
    lock: threading.RLock = field(default_factory=threading.RLock)
    stdout: bytearray = field(default_factory=bytearray)
    stderr: bytearray = field(default_factory=bytearray)
    stdout_cursor: int = 0
    stderr_cursor: int = 0
    returncode: int | None = None
    error: str = ""
    process: subprocess.Popen | None = None
    container: object = None
    status: str = "queued"
    artifacts: list = field(default_factory=list)
    context: SandboxContext | None = None
    queue: ExecutionQueue | None = None
    execution_started: threading.Event = field(default_factory=threading.Event)
    execution_done: threading.Event = field(default_factory=threading.Event)

    def append(self, stdout: bytes | None = None, stderr: bytes | None = None):
        with self.lock:
            remaining = self.limit - len(self.stdout) - len(self.stderr)
            for target, content in ((self.stdout, stdout), (self.stderr, stderr)):
                content = content or b""
                target.extend(content[:max(0, remaining)])
                remaining -= len(content)
            if remaining < 0:
                self.error = "Sandbox output limit exceeded"
                self.cancel_requested.set()

    def snapshot(self) -> dict:
        with self.lock:
            status = self.status
            if self.done.is_set() and status not in TERMINAL:
                status = "cancelled" if self.cancelled else "failed" if self.error or self.returncode != 0 else "completed"
            return {"id": self.id, "mode": self.mode, "status": status,
                    "returncode": self.returncode, "stdout": self.stdout.decode("utf-8", errors="replace"),
                    "stderr": self.stderr.decode("utf-8", errors="replace"), "error": self.error,
                    "artifacts": list(self.artifacts)}


class SandboxService:
    def __init__(self):
        self.jobs: dict[str, ExecutionJob] = {}
        self.lock = threading.RLock()
        self.image_lock = threading.RLock()
        self.last_used: dict[str, float] = {}
        self.reaper_started = False
        self.owner = uuid.uuid4().hex
        self.pending = {}
        self.dispatcher = None
        self.wake = threading.Event()

    @staticmethod
    def _control_directory() -> Path:
        from src.agent.tools.workspace_paths import get_workspace_base_path
        base = get_workspace_base_path()
        if base is None:
            raise ValueError("A workspace base path must be configured")
        directory = base / ".sandbox-control"
        if directory.is_symlink() or directory.is_junction():
            raise ValueError("Sandbox control storage cannot be a link")
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if os.name != "nt":
            directory.chmod(0o700)
        return directory

    def execution_queue(self):
        path = self._control_directory() / "executions.sqlite3"
        if path.is_symlink():
            raise ValueError("Sandbox queue cannot be a link")
        return ExecutionQueue(path)

    def recover_queue(self, queue):
        for row in queue.active():
            if process_alive(row["pid"]):
                continue
            # A dead API must not leave an executing Docker container behind.
            # Native jobs remain fenced until their recorded launcher has exited.
            if row["status"] == "running":
                if row["process_id"] and process_alive(row["process_id"]):
                    continue
                api = docker_backend.client() if row["mode"] == "docker" else None
                if api:
                    try:
                        for container in api.containers.list(all=True, filters=docker_backend.container_filter(row["user_id"])):
                            if (container.labels.get(docker_backend.USER_MOUNT) == "1"
                                    or container.labels.get("tasi.sandbox.workspace") == docker_backend.workspace_id(Path(row["workspace"]))):
                                container.stop(timeout=1)
                    finally:
                        api.close()
            queue.interrupt(row)

    def settings(self) -> SandboxSettings:
        from src.agent.vm import required
        if required():
            # The VM policy is a deployment property. Never trust a request,
            # persisted sandbox preference or historical agent version here.
            from .models import DeploymentVMSettings
            return DeploymentVMSettings()
        from src.common.config import g_config
        stored = _db().get(SETTINGS_KEY, None)
        settings = SandboxSettings.model_validate(stored if stored is not None else g_config.get("sandbox", {}))
        if self.requires_isolation() and settings.mode == "disabled":
            return settings.model_copy(update={"mode": "docker"})
        return settings

    @staticmethod
    def requires_isolation() -> bool:
        return os.getenv("TASI_SANDBOX_REQUIRE_ISOLATION") == "true"

    def enabled(self) -> bool:
        return self.execution_settings().mode != "disabled"

    def execution_settings(self) -> SandboxSettings:
        # Only the administrator can choose the execution backend.
        return self.settings()

    def host_imports_blocked(self) -> bool:
        return self.enabled()

    def _docker_settings(self) -> SandboxSettings:
        settings = self.settings()
        if settings.mode != "docker":
            raise PermissionError("Enable Docker in the system sandbox policy first")
        return settings

    def start_monitor(self):
        with self.lock:
            if not self.reaper_started:
                self.reaper_started = True
                threading.Thread(target=self._reaper, daemon=True, name="sandbox-idle-reaper").start()

    def shutdown(self):
        for job in list(self.jobs.values()):
            if not job.done.is_set():
                self.cancel(job.user_id, job.id)

    def _touch_container(self, container_id: str, timeout: int = 0):
        now = time.time()
        self.last_used[container_id] = now
        key = "system:sandbox:usage:" + container_id
        previous = _db().get(key, {})
        # Shared with delegated task processes: do not reap another process's
        # active command just because this process has no in-memory Job for it.
        _db().set(key, {"last_used": now, "active_until": max(previous.get("active_until", 0), now + timeout)})

    def save_settings(self, settings: SandboxSettings) -> dict:
        from src.agent.vm import required
        if required():
            raise PermissionError("Virtual machine isolation is enforced by the deployment")
        if self.requires_isolation() and settings.mode == "disabled":
            raise ValueError("This deployment requires sandbox isolation while Docker management is enabled.")
        if settings.mode == "native" and not native.availability()["available"]:
            raise ValueError(native.availability()["message"])
        with self.image_lock, self.lock:
            if settings.image != self.settings().image and settings.image != "tasi-sandbox:latest":
                self._image_store().require(settings.image)
            if settings.mode == "docker":
                docker_backend.validate_policy_image(settings.image)
            queue = self.execution_queue()
            for row in queue.active():
                queue.request_cancel(row["user_id"], row["id"])
            # Stop old-policy jobs before publishing a new policy. A failed write
            # leaves the old policy in place; it never weakens the boundary.
            for job in list(self.jobs.values()):
                if not job.done.is_set():
                    self.cancel(job.user_id, job.id)
            if self.settings().mode == "docker":
                api = docker_backend.policy_client()
                try:
                    for container in api.containers.list(filters=docker_backend.container_filter()):
                        container.stop(timeout=1)
                finally:
                    api.close()
            _db().set(SETTINGS_KEY, settings.model_dump())
            for name in ("src.agent.tools.tools_manager", "agent.tools.tools_manager"):
                module = sys.modules.get(name)
                if module is not None:
                    module.ToolsManager._instances.clear()
        return settings.model_dump()

    def workspace(self, user_id: str, context: SandboxContext | None = None) -> Path:
        from src.agent.tools.workspace_paths import get_user_workspace_root, get_workspace_base_path, normalize_user_id
        root = get_user_workspace_root(user_id, create=False)
        if root is None:
            raise ValueError("A workspace base path must be configured for sandbox execution")
        base = get_workspace_base_path()
        if (base / normalize_user_id(user_id)).is_symlink() or (base / normalize_user_id(user_id)).is_junction():
            raise ValueError("User workspace cannot be a symlink")
        root.relative_to(base)
        root.mkdir(parents=True, exist_ok=True)
        root = root.resolve()
        context = context or current_context.get()
        if context is not None and context.user_id != user_id:
            raise PermissionError("Sandbox context belongs to a different user")
        # Management and direct SDK calls retain the legacy user workspace.
        scope = (context.scope or self.settings().workspace_scope) if context else "user"
        if scope not in {"temporary", "user", "agent-user", "conversation"}:
            raise ValueError("Invalid sandbox workspace scope")
        if scope == "user":
            target = root / "sandbox-workspace"
        else:
            identity = (context.workspace_key or context.run_id) if scope == "temporary" else context.agent_name if scope == "agent-user" else context.session_id
            if not identity:
                raise ValueError(f"Sandbox {scope} scope requires an execution identity")
            digest = hashlib.sha256(identity.encode()).hexdigest()
            target = root / "sandbox-workspaces" / scope / digest
            for parent in (root / "sandbox-workspaces", root / "sandbox-workspaces" / scope):
                if parent.is_symlink() or parent.is_junction():
                    raise ValueError("Sandbox workspace cannot be a link")
                parent.mkdir(exist_ok=True)
        # Do not adopt a directory/symlink planted by another host-side tool.
        if target.is_symlink() or target.is_junction():
            raise ValueError("Sandbox workspace cannot be a symlink")
        target.mkdir(exist_ok=True)
        target = target.resolve()
        target.relative_to(root)
        for name in (".home", ".tmp"):
            folder = target / name
            if folder.is_symlink() or folder.is_junction():
                raise ValueError("Sandbox runtime directories cannot be symlinks")
            folder.mkdir(exist_ok=True)
        if hasattr(os, "geteuid") and os.geteuid() == 0 and self.execution_settings().mode == "docker":
            # The execution volume is deliberately separate from all user config.
            for path in (target, target / ".home", target / ".tmp"):
                os.chown(path, 65534, 65534, follow_symlinks=False)
        return target

    def resolve_path(self, user_id: str, value: str | Path | None = None) -> Path:
        root = self.workspace(user_id)
        value = str(value or ".")
        if value == "/workspace" or value.startswith("/workspace/"):
            value = value[len("/workspace"):].lstrip("/") or "."
        path = Path(value).expanduser()
        resolved = (path if path.is_absolute() else root / path).resolve()
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise PermissionError("Path is outside this user's sandbox workspace") from exc
        return resolved

    def status(self) -> dict:
        from src.agent import vm
        settings = self.settings()
        policy = {"execution_environment": settings.mode, "vm_required": settings.mode == "vm",
                  "local_dev": vm.local_development(), "vm_configured": False,
                  "vm_users_enabled": False}
        if settings.mode == "vm":
            from src.agent.vm.settings import current, execution
            if vm.docker_execution():
                ready = vm.configured()
                return {**policy, "execution_backend": "docker", "vm_configured": ready,
                        "docker_runtime": "docker" if os.getenv("TASI_DOCKER_RUNTIME") == "docker" else "kata",
                        "vm_users_enabled": bool(vm.allowed_users()), "vm_execution": execution().model_dump(),
                        "settings": settings.model_dump(), "native": {"available": False, "message": ""},
                        "docker": {"available": ready, "message": ""}, "queue": {},
                        "scope": "Tool agents execute in per-user Docker containers"}
            node = current().public()
            policy.update(vm_settings=node, vm_execution=execution().model_dump(),
                          vm_configured=bool(node["host"]) and all(node["tls"].values()),
                          vm_users_enabled=bool(node["users"]))
            return {**policy, "settings": settings.model_dump(),
                    "native": {"available": False, "message": ""},
                    "docker": {"available": False, "message": ""},
                    "queue": {}, "scope": "Tool agents execute only in per-user virtual machines"}
        docker = {"available": False, "message": ""}
        try:
            api = docker_backend.client()
            try:
                api.ping()
                docker = {"available": True, "message": ""}
            finally:
                api.close()
        except Exception as exc:
            docker["message"] = str(exc)
        return {**policy, "settings": settings.model_dump(), "native": native.availability(), "docker": docker,
                "queue": self.execution_queue().counts(),
                "scope": "shell, python, file tools; delegated agents inherit the server policy"}

    def start(self, user_id: str, command: list[str], cwd: Path | None = None, timeout: int = 120) -> ExecutionJob:
        settings = self.execution_settings()
        if settings.mode == "vm":
            raise PermissionError("Local command execution is disabled. Submit the full agent run to its VM.")
        if settings.mode == "disabled":
            raise RuntimeError("Sandbox execution is disabled")
        if not command or not all(isinstance(arg, str) and "\x00" not in arg for arg in command):
            raise ValueError("Invalid sandbox command")
        workspace = self.workspace(user_id)
        cwd = self.resolve_path(user_id, cwd or workspace)
        if not cwd.is_dir():
            raise ValueError("Sandbox working directory does not exist")
        if settings.mode == "native" and not native.availability()["available"]:
            raise RuntimeError(native.availability()["message"])
        timeout = min(max(int(timeout), 1), settings.timeout_seconds)
        job = ExecutionJob("sbx-" + uuid.uuid4().hex, user_id, settings.mode, settings.max_output_kb * 1024)
        job.context = current_context.get()
        job.queue = self.execution_queue()
        self.recover_queue(job.queue)
        with self.lock:
            # Bounded retained job/output history, and bounded command concurrency.
            for key, old in list(self.jobs.items()):
                if old.done.is_set() and time.time() - old.created > 3600:
                    self.jobs.pop(key, None)
            owned = [item for item in self.jobs.values() if item.user_id == user_id]
            for old in sorted((item for item in owned if item.done.is_set()), key=lambda x: x.created)[:-31]:
                self.jobs.pop(old.id, None)
            job.queue.enqueue(job, workspace, self.owner, settings, prepare=lambda: self.workspace(user_id, job.context))
            self.jobs[job.id] = job
            self.start_monitor()
            self.pending[job.id] = (job, command, workspace, cwd, timeout, settings)
            if self.dispatcher is None:
                self.dispatcher = threading.Thread(target=self._dispatch, args=(job.queue,), daemon=True, name="sandbox-dispatcher")
                self.dispatcher.start()
            self.wake.set()
        return job

    def _dispatch(self, queue):
        while True:
            with self.lock:
                if not self.pending:
                    self.dispatcher = None
                    return
            try:
                for job_id, cancelled, created in queue.pending(self.owner):
                    with self.lock:
                        args = self.pending.get(job_id)
                    if not args:
                        continue
                    job, _, _, _, _, settings = args
                    if cancelled or time.time() - created >= settings.queue_timeout_seconds:
                        job.error = "Sandbox command cancelled while queued" if cancelled else "Sandbox queue wait timed out"
                        job.status = "cancelled" if cancelled else "failed"
                        queue.update(job, finished=True)
                        job.done.set()
                        with self.lock:
                            self.pending.pop(job_id, None)
                job_id = queue.claim_next(self.owner, self.settings())
                if job_id:
                    with self.lock:
                        args = self.pending.pop(job_id)
                    threading.Thread(target=self._run_queued, args=args, daemon=True, name="sandbox-execution").start()
                    continue
            except Exception as exc:
                with self.lock:
                    failed = list(self.pending.values())
                    self.pending.clear()
                for args in failed:
                    job = args[0]
                    job.error = f"Sandbox admission failed: {exc}"
                    job.status = "failed"
                    try:
                        queue.update(job, finished=True)
                    finally:
                        job.done.set()
            self.wake.wait(0.1)
            self.wake.clear()

    def _run_queued(self, job, command, workspace, cwd, timeout, settings):
        from src.agent.runtime import audit

        watching = threading.Event()
        try:
            job.status = "running"
            audit.record(job.user_id, job.user_id, job.id, "sandbox_started", job.mode)
            current = self.settings()
            if job.queue.get(job.user_id, job.id)["cancel"] or docker_backend.fingerprint(current) != docker_backend.fingerprint(settings):
                job.cancel_requested.set()
                job.cancelled = True
                raise RuntimeError("Sandbox policy changed or command was cancelled")
            def watch_cancel():
                while not watching.wait(0.1):
                    try:
                        if job.queue.get(job.user_id, job.id)["cancel"]:
                            job.cancel_requested.set()
                            job.cancelled = True
                            job.error = "Sandbox command cancelled"
                            self._terminate(job)
                            return
                    except Exception:
                        job.cancel_requested.set()
                        job.error = "Sandbox queue became unavailable"
                        self._terminate(job)
                        return
            threading.Thread(target=watch_cancel, daemon=True).start()
            # Imports and collection are inside the workspace's exclusive lease.
            files = WorkspaceFiles(job.queue)
            limit = settings.max_file_mb * 1024 * 1024
            owner_uid = 65534 if settings.mode == "docker" and hasattr(os, "geteuid") and os.geteuid() == 0 else None
            files.prepare(job.context, workspace, limit, owner_uid)
            before = files.scan(workspace, limit) if job.context and job.context.session_id else {}
            if job.cancel_requested.is_set():
                raise RuntimeError("Sandbox command cancelled before execution")
            self._execute_with_usage(job, command, workspace, cwd, timeout, settings)
            # _execute marks its process as done; keep admission until artifacts
            # have been snapshotted so a following command cannot overwrite them.
            job.artifacts = files.collect(job.context, workspace, before, job.id, limit)
        except Exception as exc:
            job.error = "; ".join(part for part in (job.error, str(exc)) if part)
            if not job.done.is_set():
                job.returncode = -1
        finally:
            watching.set()
            job.execution_done.set()
            if job.returncode is None and not job.error:
                job.error = "Sandbox command finished without an exit status"
            job.status = "cancelled" if job.cancelled else "failed" if job.error or job.returncode != 0 else "completed"
            try:
                job.queue.update(job, finished=True)
                audit.record(job.user_id, job.user_id, job.id, "sandbox_" + job.status, audit.failure_category(job.error))
            finally:
                job.done.set()
                self.wake.set()

    @staticmethod
    def _persist(job):
        if job.queue:
            job.queue.update(job)

    def _execute_with_usage(self, job, command, workspace, cwd, timeout, settings):
        from src.agent.runtime.usage import consume, record

        agent = job.context.agent_name if job.context else ""
        day = consume(job.user_id, "sandbox_jobs", agent)
        started = time.monotonic()
        try:
            self._execute(job, command, workspace, cwd, timeout, settings)
        finally:
            duration_ms = round((time.monotonic() - started) * 1000)
            record(job.user_id, day, agent, "", {"sandbox_ms": duration_ms})

    def _execute(self, job, command, workspace, cwd, timeout, settings):
        api = None
        timer = None
        def deadline():
            with job.lock:
                if not job.done.is_set():
                    job.error = f"Sandbox command timed out after {timeout} seconds"
                    job.cancel_requested.set()
            self._terminate(job)
        timer = threading.Timer(timeout, deadline)
        timer.daemon = True
        timer.start()
        try:
            if settings.mode == "native":
                with process_filter() as filter_fd:
                    argv, env = native.build_command(command, workspace, cwd, settings.network_enabled, filter_fd)
                    job.process = subprocess.Popen(argv, cwd=str(cwd), env=env, stdin=subprocess.DEVNULL,
                                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
                                                   pass_fds=(filter_fd,) if filter_fd is not None else ())
                self._persist(job)
                job.execution_started.set()
                if job.cancel_requested.is_set():
                    self._terminate(job)
                def read(pipe, is_error):
                    try:
                        while data := pipe.read1(8192):
                            job.append(stderr=data) if is_error else job.append(stdout=data)
                            self._persist(job)
                            if job.cancel_requested.is_set():
                                self._terminate(job)
                                break
                    finally:
                        pipe.close()
                readers = [threading.Thread(target=read, args=(pipe, err), daemon=True)
                           for pipe, err in ((job.process.stdout, False), (job.process.stderr, True))]
                for reader in readers:
                    reader.start()
                job.returncode = job.process.wait()
                # End background descendants as well, even if they closed stdout.
                self._terminate(job)
                for reader in readers:
                    reader.join(timeout=2)
            else:
                api = docker_backend.client()
                job.container = docker_backend.ensure_container(api, job.user_id, workspace, settings, job.context)
                self._persist(job)
                self._touch_container(job.container.id, timeout + 10)
                if job.cancel_requested.is_set():
                    self._terminate(job)
                    return
                relative = cwd.relative_to(workspace).as_posix()
                container_cwd = "/workspace" + ("/" + relative if relative != "." else "")
                # Absolute paths supplied by trusted tool wrappers are translated.
                argv = ["/workspace/" + Path(arg).relative_to(workspace).as_posix()
                        if Path(arg).is_absolute() and Path(arg).is_relative_to(workspace) else arg for arg in command]
                result = api.api.exec_create(job.container.id, argv, stdout=True, stderr=True, workdir=container_cwd)
                job.execution_started.set()
                for stdout, stderr in api.api.exec_start(result["Id"], stream=True, demux=True):
                    job.append(stdout, stderr)
                    self._persist(job)
                    if job.cancel_requested.is_set():
                        self._terminate(job)
                        break
                job.returncode = api.api.exec_inspect(result["Id"]).get("ExitCode")
                # An exited shell can leave detached children behind. End the
                # container's processes before snapshotting or releasing its lease.
                self._terminate(job)
                self._touch_container(job.container.id)
        except Exception as exc:
            job.error = job.error or str(exc)
            self._terminate(job)
        finally:
            timer.cancel()
            with job.lock:
                job.execution_done.set()
            if api:
                api.close()
            if not job.queue:
                job.done.set()

    @staticmethod
    def _terminate(job):
        if job.process:
            try:
                if hasattr(os, "killpg"):
                    os.killpg(job.process.pid, signal.SIGKILL)
                elif job.process.poll() is None:
                    job.process.kill()
            except (ProcessLookupError, PermissionError):
                pass
        # A late cancel or timer must not stop the next session's command.
        with job.lock:
            if job.container and not job.execution_done.is_set():
                try:
                    job.container.stop(timeout=1)
                except Exception:
                    pass

    def get_job(self, user_id: str, job_id: str) -> ExecutionJob:
        job = self.jobs.get(job_id)
        if not job or job.user_id != user_id:
            raise ValueError("Sandbox command not found")
        return job

    def read_job(self, user_id: str, job_id: str, pattern: str | None = None) -> dict:
        if job_id not in self.jobs:
            row = self.execution_queue().get(user_id, job_id)
            result = json.loads(row["result"]) if row["result"] else {"id": job_id, "stdout": "", "stderr": "", "returncode": None, "error": "", "artifacts": []}
            result["status"] = row["status"]
            if pattern:
                matcher = re.compile(pattern)
                for key in ("stdout", "stderr"):
                    result[key] = "\n".join(line for line in result[key].splitlines() if matcher.search(line))
            return result
        job = self.get_job(user_id, job_id)
        matcher = re.compile(pattern) if pattern else None
        with job.lock:
            result = job.snapshot()
            result["stdout"] = job.stdout.decode("utf-8", errors="replace" if job.done.is_set() else "ignore")
            result["stderr"] = job.stderr.decode("utf-8", errors="replace" if job.done.is_set() else "ignore")
            stdout = result["stdout"][job.stdout_cursor:]
            stderr = result["stderr"][job.stderr_cursor:]
            job.stdout_cursor = len(result["stdout"])
            job.stderr_cursor = len(result["stderr"])
            if matcher:
                stdout = "\n".join(line for line in stdout.splitlines() if matcher.search(line))
                stderr = "\n".join(line for line in stderr.splitlines() if matcher.search(line))
            return {**result, "stdout": stdout, "stderr": stderr}

    def cancel(self, user_id: str, job_id: str) -> dict:
        if job_id not in self.jobs:
            self.execution_queue().request_cancel(user_id, job_id)
            return self.read_job(user_id, job_id)
        job = self.get_job(user_id, job_id)
        if not job.done.is_set():
            if job.queue:
                job.queue.request_cancel(user_id, job_id)
                self.wake.set()
            job.cancel_requested.set()
            job.cancelled = True
            job.error = "Sandbox command cancelled"
            self._terminate(job)
        return job.snapshot()

    def run(self, user_id: str, command: list[str], cwd: Path | None = None, timeout: int = 120) -> dict:
        job = self.start(user_id, command, cwd, timeout)
        settings = self.settings()
        job.done.wait(settings.queue_timeout_seconds + min(timeout, settings.timeout_seconds) + 60)
        if not job.done.is_set():
            self.cancel(user_id, job.id)
            raise TimeoutError("Sandbox backend did not finish before its deadline")
        return job.snapshot()

    def artifacts(self, user_id: str, session_id: str) -> list[dict]:
        return WorkspaceFiles(self.execution_queue()).list(user_id, session_id)

    def cleanup_temporary(self, settings):
        from src.agent.tools.workspace_paths import get_workspace_base_path
        base = get_workspace_base_path()
        def remove(path, mode, user):
            relative = path.relative_to(base)
            if (len(relative.parts) != 4 or relative.parts[1:3] != ("sandbox-workspaces", "temporary")
                    or not re.fullmatch("[a-f0-9]{64}", relative.parts[3])):
                raise ValueError("Invalid temporary workspace cleanup target")
            for parent in (path, *path.parents):
                if parent == base:
                    break
                if parent.is_symlink() or parent.is_junction():
                    raise ValueError("Temporary workspace cleanup cannot follow links")
            path.resolve().relative_to(base.resolve())
            if mode == "docker":
                api = docker_backend.client()
                try:
                    for container in api.containers.list(all=True, filters=docker_backend.container_filter(user)):
                        if instance_workspace(container) == path:
                            container.remove(force=True)
                finally:
                    api.close()
            if path.exists():
                shutil.rmtree(path)
        self.execution_queue().expire_temporary(time.time() - settings.idle_minutes * 60, remove)

    def instances(self) -> list[dict]:
        api = docker_backend.client()
        try:
            return [docker_backend.info(c) for c in api.containers.list(all=True, filters=docker_backend.container_filter())]
        finally:
            api.close()

    def create_instance(self, user_id: str) -> dict:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", user_id):
            raise ValueError("Invalid sandbox owner user ID")
        with self.image_lock, closing(docker_backend.client()) as api:
            settings = self._docker_settings()
            owned = api.containers.list(all=True, filters=docker_backend.container_filter(user_id))
            # Reopening an instance keeps the last work directory, including
            # when upgrading the user's most recent per-conversation container.
            latest = max(owned, key=lambda c: (c.name == docker_backend.container_name(user_id),
                                              c.attrs.get("Created", "")), default=None)
            workspace = instance_workspace(latest) if latest else self.workspace(user_id)
            with self.execution_queue().reserve_snapshot(workspace, user_id=user_id):
                if latest and instance_workspace(latest) != workspace:
                    raise ValueError("The active workspace changed. Refresh the instance list.")
                name = docker_backend.info(latest)["workspace_name"] if latest else user_id
                container = docker_backend.ensure_container(api, user_id, workspace, settings, workspace_name=name)
                self._touch_container(container.id)
                result = docker_backend.info(container)
            self.start_monitor()
            return result

    def instance_action(self, container_id: str, action: str) -> dict:
        if action not in {"start", "stop", "remove"}:
            raise ValueError("Invalid sandbox action")
        with self.image_lock, closing(docker_backend.client()) as api:
            container = docker_backend.managed_container(api, container_id)
            owner = container.labels[docker_backend.OWNER]
            queue = self.execution_queue()
            workspace = instance_workspace(container) if action == "start" else queue.path.parent / container.id
            with queue.reserve_snapshot(workspace, user_id=owner):
                if action == "remove":
                    container.remove(force=True)
                    self.last_used.pop(container.id, None)
                    return {"id": container_id, "status": "removed"}
                if action == "start":
                    settings = self._docker_settings()
                    if (container.labels.get(docker_backend.POLICY) != docker_backend.fingerprint(settings) or
                            container.labels.get("tasi.sandbox.image_id") != api.images.get(settings.image).id):
                        raise ValueError("Sandbox policy changed; remove this instance and create a new one")
                    if instance_workspace(container) != workspace:
                        raise ValueError("The active workspace changed. Refresh the instance list.")
                    container = docker_backend.ensure_container(api, owner, workspace, settings,
                                                               workspace_name=docker_backend.info(container)["workspace_name"])
                    self._touch_container(container.id)
                else:
                    container.stop(timeout=3)
                return docker_backend.info(container)

    def _image_store(self):
        return ImageStore(self.execution_queue().path.parent)

    def vm_image_store(self):
        from .vm_image_store import VmImageStore
        return VmImageStore(self._control_directory())

    def vm_image_inventory(self):
        return {"images": self.vm_image_store().images(),
                "legacy_images": ImageStore.managed_history(self._control_directory())}

    def images(self) -> list[dict]:
        return self._image_store().images()

    def load_image(self, stream) -> list[dict]:
        return self._image_store().upload(stream)

    def save_instance_image(self, container_id: str, reference: str, workspace_id: str | None = None) -> dict:
        with self.image_lock, closing(docker_backend.policy_client()) as api:
            container = docker_backend.managed_container(api, container_id)
            workspace = instance_workspace(container)
            with self.execution_queue().reserve_snapshot(workspace, user_id=container.labels[docker_backend.OWNER]):
                container.reload()
                if (instance_workspace(container) != workspace
                        or (workspace_id is not None and docker_backend.workspace_id(workspace) != workspace_id)):
                    raise ValueError("The active workspace changed. Refresh the instance list.")
                if container.status != "exited":
                    raise ValueError("Stop the sandbox before saving its environment")
                return self._image_store().snapshot(api, container, reference, self.settings().image)

    def export_image(self, image_id: str):
        return self._image_store().export(image_id)

    def delete_image(self, reference: str) -> None:
        with self.image_lock:
            self._image_store().delete(reference, self.settings().image)

    def _reaper(self):
        while True:
            time.sleep(30)
            try:
                settings = self.settings()
                self.recover_queue(self.execution_queue())
                self.cleanup_temporary(settings)
                if settings.mode != "docker":
                    continue
                api = docker_backend.client()
                try:
                    for container in api.containers.list(filters=docker_backend.container_filter()):
                        container.reload()
                        if any(api.api.exec_inspect(exec_id).get("Running") for exec_id in container.attrs.get("ExecIDs") or []):
                            continue
                        if any(not job.done.is_set() and job.container and job.container.id == container.id
                               for job in list(self.jobs.values())):
                            continue
                        usage = _db().get("system:sandbox:usage:" + container.id, {})
                        last = max(usage.get("last_used", 0), usage.get("active_until", 0),
                                   self.last_used.get(container.id, float(container.labels.get("tasi.sandbox.created", time.time()))))
                        if time.time() - last > settings.idle_minutes * 60:
                            container.stop(timeout=3)
                finally:
                    api.close()
            except Exception:
                # A stopped/unavailable Docker daemon must not crash the API.
                continue


sandbox_service = SandboxService()
