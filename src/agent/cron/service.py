from __future__ import annotations

import asyncio
import json
import threading
import time
import uuid
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from src.agent.agents_manager import AgentsManager
from src.agent.cron.types import CronJob, CronJobState, CronSchedule
from src.agent.runtime.context import without_sandbox_overrides
from src.agent.runtime.usage import record_agent_invocation
from src.agent.tools.workspace_paths import (
    get_user_workspace_root,
    get_workspace_base_path,
    normalize_user_id,
)
from src.common import g_config, logger
from src.common.history import append_history_record


_CRON_CONTEXT = threading.local()


def is_cron_execution_active() -> bool:
    return bool(getattr(_CRON_CONTEXT, "active", False))


class CronExecutionContext:
    def __enter__(self):
        self._previous = getattr(_CRON_CONTEXT, "active", False)
        _CRON_CONTEXT.active = True
        return self

    def __exit__(self, exc_type, exc, tb):
        _CRON_CONTEXT.active = self._previous
        return False


def _now_ms() -> int:
    return int(time.time() * 1000)


def _ensure_timezone(tz_name: str) -> ZoneInfo:
    return ZoneInfo(tz_name)


def _parse_cron_field(field: str, minimum: int, maximum: int) -> set[int] | None:
    value = field.strip()
    if value == "*":
        return None

    allowed: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            raise ValueError(f"Invalid cron field '{field}'")

        step = 1
        if "/" in part:
            base, step_value = part.split("/", 1)
            part = base or "*"
            step = int(step_value)
            if step <= 0:
                raise ValueError(f"Invalid cron step '{field}'")

        if part == "*":
            start = minimum
            end = maximum
        elif "-" in part:
            start_text, end_text = part.split("-", 1)
            start = int(start_text)
            end = int(end_text)
        else:
            start = int(part)
            end = int(part)

        if start < minimum or end > maximum or start > end:
            raise ValueError(f"Invalid cron range '{field}'")

        allowed.update(range(start, end + 1, step))

    return allowed


def _cron_weekday(dt: datetime) -> int:
    return (dt.weekday() + 1) % 7


def _matches_cron(expr: str, current: datetime) -> bool:
    fields = expr.split()
    if len(fields) != 5:
        raise ValueError("Cron expression must have 5 fields: minute hour day month weekday")

    minute_values = _parse_cron_field(fields[0], 0, 59)
    hour_values = _parse_cron_field(fields[1], 0, 23)
    day_values = _parse_cron_field(fields[2], 1, 31)
    month_values = _parse_cron_field(fields[3], 1, 12)
    weekday_values = _parse_cron_field(fields[4], 0, 7)

    weekday_match_values = None
    if weekday_values is not None:
        weekday_match_values = {0 if value == 7 else value for value in weekday_values}

    minute_match = minute_values is None or current.minute in minute_values
    hour_match = hour_values is None or current.hour in hour_values
    month_match = month_values is None or current.month in month_values
    day_match = day_values is None or current.day in day_values
    weekday_match = weekday_match_values is None or _cron_weekday(current) in weekday_match_values

    if not (minute_match and hour_match and month_match):
        return False

    if day_values is None and weekday_match_values is None:
        return True
    if day_values is None:
        return weekday_match
    if weekday_match_values is None:
        return day_match
    return day_match or weekday_match


def _next_cron_run_ms(expr: str, tz_name: str, after_ms: int) -> int | None:
    tzinfo = _ensure_timezone(tz_name)
    current = datetime.fromtimestamp(after_ms / 1000, tz=tzinfo)
    current = current.replace(second=0, microsecond=0) + timedelta(minutes=1)

    max_iterations = 60 * 24 * 366 * 5
    for _ in range(max_iterations):
        if _matches_cron(expr, current):
            return int(current.timestamp() * 1000)
        current += timedelta(minutes=1)
    return None


class CronService:
    _CURRENT_AGENT_ALIASES = {"", "current", "current_agent", "self", "this"}

    def __init__(
        self,
        *,
        user_id: str,
        storage_dir: Path,
        poll_interval_seconds: float = 1.0,
        default_timezone: str = "Asia/Shanghai",
    ) -> None:
        self.user_id = normalize_user_id(user_id)
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.jobs_path = self.storage_dir / "jobs.json"
        self.poll_interval_seconds = max(float(poll_interval_seconds), 0.2)
        self.default_timezone = default_timezone
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._running_job_ids: set[str] = set()
        self._jobs: dict[str, CronJob] = {}
        self._load_jobs()

    def start(self) -> None:
        with self._lock:
            if self._thread and self._thread.is_alive():
                return
            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._run_loop,
                name=f"cron-service-{self.user_id}",
                daemon=True,
            )
            self._thread.start()
            logger.info("Started cron service for user %s", self.user_id)

    def stop(self) -> None:
        self._stop_event.set()
        thread = self._thread
        if thread and thread.is_alive():
            thread.join(timeout=2.0)
        logger.info("Stopped cron service for user %s", self.user_id)

    def _load_jobs(self) -> None:
        if not self.jobs_path.exists():
            return

        try:
            payload = json.loads(self.jobs_path.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.warning("Failed to load cron jobs from %s: %s", self.jobs_path, exc)
            return

        jobs: dict[str, CronJob] = {}
        for item in payload.get("jobs", []):
            try:
                job = CronJob.from_dict(item)
                if not isinstance(job.user_id, str) or normalize_user_id(job.user_id) != self.user_id:
                    logger.warning("Skipping cron job %s with mismatched owner in %s", job.id, self.jobs_path)
                    continue
                jobs[job.id] = job
            except Exception as exc:
                logger.warning("Skipping invalid cron job payload: %s", exc)

        self._jobs = jobs
        changed = False
        now_ms = _now_ms()
        removable_job_ids: list[str] = []
        for job in self._jobs.values():
            try:
                next_run = self._compute_next_run_ms(job.schedule, now_ms)
            except (TypeError, ValueError) as exc:
                logger.warning("Skipping cron job %s with invalid schedule: %s", job.id, exc)
                removable_job_ids.append(job.id)
                changed = True
                continue
            if next_run != job.state.next_run_at_ms:
                job.state.next_run_at_ms = next_run
                if job.state.status == "running":
                    job.state.status = "idle"
                changed = True
            if self._should_remove_completed_job(job):
                removable_job_ids.append(job.id)
                changed = True
        for job_id in removable_job_ids:
            self._jobs.pop(job_id, None)
        if changed:
            self._persist_locked()

    def _persist_locked(self) -> None:
        payload = {
            "user_id": self.user_id,
            "default_timezone": self.default_timezone,
            "jobs": [job.to_dict() for job in self._jobs.values()],
        }
        self.jobs_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _compute_next_run_ms(self, schedule: CronSchedule, after_ms: int) -> int | None:
        if schedule.kind == "every":
            if not schedule.every_seconds or schedule.every_seconds <= 0:
                raise ValueError("every_seconds must be > 0")
            return after_ms + schedule.every_seconds * 1000
        if schedule.kind == "cron":
            if not schedule.expr:
                raise ValueError("cron expression is required")
            tz_name = schedule.tz or self.default_timezone
            return _next_cron_run_ms(schedule.expr, tz_name, after_ms)
        if schedule.kind == "at":
            if schedule.at_ms is None:
                raise ValueError("at time is required")
            return schedule.at_ms if schedule.at_ms > after_ms else None
        raise ValueError(f"Unsupported schedule kind: {schedule.kind}")

    @staticmethod
    def _should_remove_completed_job(job: CronJob) -> bool:
        return job.delete_after_run and job.state.next_run_at_ms is None and job.state.last_status in {"success", "failed"}

    def add_job(
        self,
        *,
        name: str,
        message: str,
        schedule: CronSchedule,
        deliver: bool = True,
        agent_name: str = "loop_agent",
        session_id: str = "",
        agent_args: dict[str, Any] | None = None,
        delete_after_run: bool = False,
    ) -> CronJob:
        now_ms = _now_ms()
        job = CronJob(
            id=uuid.uuid4().hex[:12],
            name=name,
            message=message,
            schedule=schedule,
            user_id=self.user_id,
            agent_name=agent_name or "loop_agent",
            session_id=session_id or "",
            deliver=deliver,
            delete_after_run=delete_after_run,
            created_at_ms=now_ms,
            agent_args=deepcopy(without_sandbox_overrides(agent_args)),
            state=CronJobState(
                status="idle",
                next_run_at_ms=self._compute_next_run_ms(schedule, now_ms),
            ),
        )
        with self._lock:
            logger.info("Time %s: Adding cron job %s for user %s with schedule=%s", datetime.now(), job.id, self.user_id, schedule.to_dict())
            self._jobs[job.id] = job
            self._persist_locked()
        self.start()
        return job

    def list_jobs(self) -> list[CronJob]:
        with self._lock:
            return [deepcopy(job) for job in self._jobs.values()]

    def get_job(self, job_id: str) -> CronJob | None:
        with self._lock:
            job = self._jobs.get(job_id)
            return deepcopy(job) if job else None

    def update_job(
        self,
        job_id: str,
        *,
        name: str | None = None,
        message: str | None = None,
        schedule: CronSchedule | None = None,
        deliver: bool | None = None,
        agent_name: str | None = None,
        session_id: str | None = None,
        enabled: bool | None = None,
        agent_args: dict[str, Any] | None = None,
        delete_after_run: bool | None = None,
    ) -> CronJob | None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None

            if name is not None:
                job.name = name
            if message is not None:
                job.message = message
            if schedule is not None:
                job.schedule = schedule
                job.state.next_run_at_ms = self._compute_next_run_ms(schedule, _now_ms())
                if job.state.status != "running":
                    job.state.status = "idle"
            if deliver is not None:
                job.deliver = deliver
            if agent_name is not None:
                job.agent_name = agent_name or "loop_agent"
            if session_id is not None:
                job.session_id = session_id or ""
            if enabled is not None:
                job.enabled = enabled
            if agent_args is not None:
                job.agent_args = deepcopy(without_sandbox_overrides(agent_args))
            if delete_after_run is not None:
                job.delete_after_run = delete_after_run

            self._persist_locked()
            updated = deepcopy(job)

        self.start()
        return updated

    def set_enabled(self, job_id: str, enabled: bool) -> CronJob | None:
        return self.update_job(job_id, enabled=enabled)

    def remove_job(self, job_id: str) -> str:
        with self._lock:
            if job_id not in self._jobs:
                return "not_found"
            del self._jobs[job_id]
            self._persist_locked()
        return "removed"

    def run_job_now(self, job_id: str) -> str:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return "not_found"
            if job_id in self._running_job_ids:
                return "running"
            self._running_job_ids.add(job_id)
            job.state.status = "running"
            self._persist_locked()

        worker = threading.Thread(
            target=self._execute_job,
            args=(job_id,),
            daemon=True,
            name=f"cron-job-manual-{self.user_id}-{job_id}",
        )
        worker.start()
        return "started"

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                self._dispatch_due_jobs()
            except Exception as exc:
                logger.error("Cron loop error for user %s: %s", self.user_id, exc)
            self._stop_event.wait(self.poll_interval_seconds)

    def _dispatch_due_jobs(self) -> None:
        now_ms = _now_ms()
        due_job_ids: list[str] = []
        with self._lock:
            for job in self._jobs.values():
                if not job.enabled or job.state.next_run_at_ms is None:
                    continue
                if job.id in self._running_job_ids:
                    continue
                if job.state.next_run_at_ms <= now_ms:
                    self._running_job_ids.add(job.id)
                    job.state.status = "running"
                    due_job_ids.append(job.id)
            if due_job_ids:
                self._persist_locked()

        for job_id in due_job_ids:
            worker = threading.Thread(
                target=self._execute_job,
                args=(job_id,),
                daemon=True,
                name=f"cron-job-{self.user_id}-{job_id}",
            )
            worker.start()

    def _execute_job(self, job_id: str) -> None:
        logger.info("Time %s: Cron job %s triggered for user %s", datetime.now(), job_id, self.user_id)
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                self._running_job_ids.discard(job_id)
                return
            job_snapshot = deepcopy(job)

        result_text = ""
        error_text = None
        started_at_ms = _now_ms()

        append_history_record(
            "cron_trigger",
            job_snapshot.message,
            user_id=self.user_id,
            session_id=job_snapshot.session_id or job_snapshot.id,
            agent_name=job_snapshot.agent_name,
            source="cron",
            extra={"job_id": job_snapshot.id, "job_name": job_snapshot.name},
        )

        try:
            result_text = self._run_agent_job(job_snapshot)
            if job_snapshot.deliver and result_text:
                append_history_record(
                    "cron_result",
                    result_text,
                    user_id=self.user_id,
                    session_id=job_snapshot.session_id or job_snapshot.id,
                    agent_name=job_snapshot.agent_name,
                    source="cron",
                    extra={"job_id": job_snapshot.id, "job_name": job_snapshot.name},
                )
        except Exception as exc:
            error_text = str(exc)
            append_history_record(
                "cron_error",
                error_text,
                user_id=self.user_id,
                session_id=job_snapshot.session_id or job_snapshot.id,
                agent_name=job_snapshot.agent_name,
                source="cron",
                extra={"job_id": job_snapshot.id, "job_name": job_snapshot.name},
            )

        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                self._running_job_ids.discard(job_id)
                return

            job.state.last_run_at_ms = started_at_ms
            job.state.run_count += 1
            job.state.last_result = result_text[:2000] if result_text else None
            job.state.last_error = error_text
            job.state.last_status = "failed" if error_text else "success"
            job.state.status = "failed" if error_text else "success"

            next_run = self._compute_next_run_ms(job.schedule, _now_ms())
            if job.schedule.kind == "at":
                next_run = None
            job.state.next_run_at_ms = next_run

            if self._should_remove_completed_job(job):
                del self._jobs[job_id]
            self._running_job_ids.discard(job_id)
            self._persist_locked()

        logger.info(
            "Cron job %s finished for user %s with status=%s",
            job_snapshot.id,
            self.user_id,
            "failed" if error_text else "success",
        )

    def _run_agent_job(self, job: CronJob) -> str:
        resolved_agent_name = self._resolve_job_agent_name(job)
        from src.agent import vm
        if not job.user_id or job.user_id != self.user_id:
            raise PermissionError("Scheduled VM tasks require a matching user")
        if vm.required(job.user_id):
            from src.agent.runtime.service import run_service
            from src.common.messages import AppRequestMessage

            row = run_service.start(AppRequestMessage(
                user_id=self.user_id, session_id=job.session_id or f"cron_{job.id}",
                agent_name=resolved_agent_name, message={"text": job.message},
                agent_args=job.agent_args,
            ))
            # Reuse chat concurrency, cancellation, approvals, and usage accounting.
            final = []
            for line in run_service.stream(self.user_id, row["id"]):
                if line.strip():
                    chunk = json.loads(line).get("chunk", {}).get("chunk_message", {})
                    if chunk.get("chunk_type") == "final_chunk" and chunk.get("data_type") == "text":
                        final.append(str(chunk.get("content") or ""))
            result = run_service.get(self.user_id, row["id"])
            if result["status"] != "completed":
                raise RuntimeError(result.get("error") or result["status"])
            return "".join(final).strip() or "(no output)"
        agent = AgentsManager(user_id=self.user_id).load_agent(
            agent_name=resolved_agent_name,
            user_id=self.user_id,
            session_id=job.session_id or f"cron_{job.id}",
            args={
                **deepcopy(job.agent_args or {}),
                "cron_job_id": job.id,
                "cron_job_name": job.name,
                "cron_triggered": True,
            },
        )
        if agent is None:
            raise RuntimeError(f"Agent not found: {resolved_agent_name}")

        query = job.message
        final_parts: list[str] = []
        fallback_parts: list[str] = []

        try:
            with CronExecutionContext():
                record_agent_invocation(agent)
                for chunk in agent.generate(query=query, history=[]):
                    content = getattr(chunk, "content", None)
                    if not content:
                        continue
                    text = str(content)
                    fallback_parts.append(text)
                    if getattr(chunk, "chunk_type", "") == "final_chunk" and getattr(chunk, "data_type", "") == "text":
                        final_parts.append(text)
        finally:
            try:
                asyncio.run(agent.close())
            except Exception:
                logger.debug("Ignoring cron agent close failure", exc_info=True)

        result = "".join(final_parts).strip() or "\n".join(fallback_parts).strip()
        return result or "(no output)"

    def _resolve_job_agent_name(self, job: CronJob) -> str:
        normalized = str(job.agent_name or "").strip()
        if normalized.lower() not in self._CURRENT_AGENT_ALIASES:
            return normalized

        agent_args = dict(job.agent_args or {})
        caller_agent_name = str(agent_args.get("caller_agent_name") or "").strip()
        return caller_agent_name or "loop_agent"


class CronServiceRegistry:
    _services: dict[str, CronService] = {}
    _lock = threading.Lock()

    @classmethod
    def apply_settings(cls, config):
        with cls._lock:
            for service in cls._services.values():
                service.poll_interval_seconds = max(float(config.get("poll_interval_seconds", 1)), 0.2)
                service.default_timezone = str(config.get("timezone") or "Asia/Shanghai")

    @classmethod
    def _resolve_storage_dir(cls, user_id: str) -> Path:
        try:
            user_root = get_user_workspace_root(user_id, create=True)
            if user_root is not None:
                return user_root / "cron"
        except OSError as exc:
            logger.warning("Falling back to local cron storage for user %s: %s", user_id, exc)
        return (Path.cwd() / "data" / normalize_user_id(user_id) / "cron").resolve()

    @classmethod
    def get_service(cls, user_id: str) -> CronService:
        normalized_user_id = normalize_user_id(user_id)
        with cls._lock:
            if normalized_user_id not in cls._services:
                cron_config = dict(g_config.get("cron", {}) or {})
                service = CronService(
                    user_id=normalized_user_id,
                    storage_dir=cls._resolve_storage_dir(normalized_user_id),
                    poll_interval_seconds=float(cron_config.get("poll_interval_seconds", 1.0)),
                    default_timezone=str(cron_config.get("timezone", "Asia/Shanghai")),
                )
                service.start()
                cls._services[normalized_user_id] = service
            return cls._services[normalized_user_id]

    @classmethod
    def start_all(cls) -> None:
        base_path = get_workspace_base_path()
        if not base_path or not base_path.is_dir():
            return
        for child in base_path.iterdir():
            # Workspace also contains logs, caches, and old test artifacts.
            # Restoring cron must never create storage for those directories.
            if child.is_symlink() or not child.is_dir() or normalize_user_id(child.name) != child.name:
                continue
            storage_dir = child / "cron"
            if not (storage_dir / "jobs.json").is_file():
                continue
            try:
                with cls._lock:
                    service = cls._services.get(child.name)
                    if service is None:
                        cron_config = dict(g_config.get("cron", {}) or {})
                        service = CronService(
                            user_id=child.name,
                            storage_dir=storage_dir,
                            poll_interval_seconds=float(cron_config.get("poll_interval_seconds", 1.0)),
                            default_timezone=str(cron_config.get("timezone", "Asia/Shanghai")),
                        )
                    runnable = any(
                        job.enabled and job.state.next_run_at_ms is not None
                        and isinstance(job.user_id, str) and normalize_user_id(job.user_id) == child.name
                        for job in service.list_jobs()
                    )
                    if not runnable:
                        continue
                    service.start()
                    cls._services[child.name] = service
            except Exception as exc:
                logger.warning("Failed to start cron service for user %s: %s", child.name, exc)

    @classmethod
    def stop_all(cls) -> None:
        with cls._lock:
            services = list(cls._services.values())
            cls._services = {}
        for service in services:
            try:
                service.stop()
            except Exception as exc:
                logger.warning("Failed to stop cron service for user %s: %s", service.user_id, exc)
