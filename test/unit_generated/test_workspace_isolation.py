from pathlib import Path
from unittest.mock import MagicMock

from src.agent.tools.workspace_paths import get_user_workspace_root, get_workspace_base_path, get_runtime_root
from test.unit_generated import _helpers


def test_generated_mock_users_are_confined_to_the_test_workspace(tmp_path):
    workspace = get_workspace_base_path()
    assert workspace == tmp_path / "workspace"
    mock_user = MagicMock(name="isolated_request_user")
    created = get_user_workspace_root(mock_user, create=True)
    assert created is not None and created.is_dir()
    assert created.is_relative_to(workspace)
    assert not (get_runtime_root() / "workspace" / created.name).exists()
    assert _helpers._runtime_tmp_dir().is_relative_to(tmp_path)


def test_generated_registry_is_not_reused_between_tests(tmp_path):
    from src.agent.cron.service import CronServiceRegistry

    assert CronServiceRegistry._services == {}
    assert get_workspace_base_path() == tmp_path / "workspace"
