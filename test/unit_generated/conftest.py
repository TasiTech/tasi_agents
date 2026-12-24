"""Keep generated behavior probes out of the real user workspace."""

import pytest


@pytest.fixture(autouse=True)
def isolated_generated_workspace(monkeypatch, tmp_path):
    from src.common import g_config
    from src.agent.cron.service import CronServiceRegistry
    from test.unit_generated import _helpers

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(workspace)})
    monkeypatch.setattr(_helpers, "_GENERATED_TMP_ROOT", tmp_path / "artifacts")
    # Avoid reusing workers from another test and stop workers before restoring
    # the workspace setting, so teardown cannot write to the real workspace.
    monkeypatch.setattr(CronServiceRegistry, "_services", {})
    monkeypatch.setattr("src.agent.cron.service.CronService._run_agent_job", lambda self, job: "generated test result")
    try:
        yield
    finally:
        CronServiceRegistry.stop_all()
