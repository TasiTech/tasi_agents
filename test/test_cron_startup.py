import json
import time

from src.agent.cron.service import CronService, CronServiceRegistry
from src.agent.cron.types import CronSchedule


def test_startup_restores_only_users_with_runnable_persisted_jobs(monkeypatch, tmp_path):
    started = []
    monkeypatch.setattr("src.agent.cron.service.get_workspace_base_path", lambda: tmp_path)
    monkeypatch.setattr(CronServiceRegistry, "_services", {})
    monkeypatch.setattr(CronService, "start", lambda self: started.append(self.user_id))

    def persisted(user_id, enabled=True):
        service = CronService(user_id=user_id, storage_dir=tmp_path / user_id / "cron")
        job = service.add_job(name="scheduled", message="work", schedule=CronSchedule(kind="every", every_seconds=3600))
        if not enabled:
            service.set_enabled(job.id, False)
        return service

    active = persisted("active_user")
    active_payload = json.loads(active.jobs_path.read_text(encoding="utf-8"))
    active_payload["jobs"].append({**active_payload["jobs"][0], "id": "bad_schedule", "schedule": {"kind": "every", "every_seconds": 0}})
    active.jobs_path.write_text(json.dumps(active_payload), encoding="utf-8")
    persisted("paused_user", enabled=False)
    finished = CronService(user_id="finished_user", storage_dir=tmp_path / "finished_user" / "cron")
    finished.add_job(name="past", message="work", schedule=CronSchedule(kind="at", at_ms=int(time.time() * 1000) - 60000))
    CronService(user_id="empty_user", storage_dir=tmp_path / "empty_user" / "cron")._persist_locked()
    for name in ("log", "cache", "MagicMock_name_req_mock_2.user_id_id_1234"):
        (tmp_path / name).mkdir()
    broken = tmp_path / "broken_user" / "cron"
    broken.mkdir(parents=True)
    (broken / "jobs.json").write_text("not json", encoding="utf-8")
    invalid = tmp_path / "invalid_user" / "cron"
    invalid.mkdir(parents=True)
    (invalid / "jobs.json").write_text(json.dumps({"jobs": [{"id": "missing_required_fields"}]}), encoding="utf-8")
    mismatched = persisted("wrong_owner")
    payload = json.loads(mismatched.jobs_path.read_text(encoding="utf-8"))
    payload["jobs"][0]["user_id"] = "another_user"
    mismatched.jobs_path.write_text(json.dumps(payload), encoding="utf-8")

    started.clear()
    CronServiceRegistry.start_all()

    assert started == ["active_user"]
    assert set(CronServiceRegistry._services) == {"active_user"}
    assert len(CronServiceRegistry._services["active_user"].list_jobs()) == 1
    assert not (tmp_path / "log" / "cron").exists()
    assert not (tmp_path / "cache" / "cron").exists()
    assert not (tmp_path / "MagicMock_name_req_mock_2.user_id_id_1234" / "cron").exists()


def test_startup_with_missing_workspace_does_not_create_it(monkeypatch, tmp_path):
    workspace = tmp_path / "missing"
    monkeypatch.setattr("src.agent.cron.service.get_workspace_base_path", lambda: workspace)
    monkeypatch.setattr(CronServiceRegistry, "_services", {})
    CronServiceRegistry.start_all()
    assert not workspace.exists()
    assert CronServiceRegistry._services == {}


def test_users_without_persisted_jobs_can_still_create_jobs_on_demand(monkeypatch, tmp_path):
    started = []
    monkeypatch.setattr(CronServiceRegistry, "_services", {})
    monkeypatch.setattr(CronServiceRegistry, "_resolve_storage_dir", classmethod(lambda cls, user_id: tmp_path / user_id / "cron"))
    monkeypatch.setattr(CronService, "start", lambda self: started.append(self.user_id))
    service = CronServiceRegistry.get_service("new_user")
    assert started == ["new_user"]
    job = service.add_job(name="new", message="work", schedule=CronSchedule(kind="every", every_seconds=3600))
    assert set(started) == {"new_user"}
    assert service.get_job(job.id) is not None
