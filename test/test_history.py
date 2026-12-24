import shutil
import uuid
import json
from pathlib import Path

import pytest

from src.common.history import (
    append_history_record,
    delete_history_records,
    list_history_sessions,
    load_history_records,
)
from src.common import history as history_module
from src.common.session_store import append_system_prompt_history, update_session_metadata


def _make_test_dir() -> Path:
    test_dir = Path("test/.history_tmp") / uuid.uuid4().hex
    test_dir.mkdir(parents=True, exist_ok=True)
    return test_dir


def test_delete_history_records_by_user_and_session() -> None:
    test_dir = _make_test_dir()
    history_path = test_dir / "history.jsonl"
    append_history_record("user_text", "hello", user_id="u1", session_id="s1", file_path=history_path)
    append_history_record("final_result", "world", user_id="u1", session_id="s1", file_path=history_path)
    append_history_record("user_text", "keep-session", user_id="u1", session_id="s2", file_path=history_path)
    append_history_record("user_text", "keep-user", user_id="u2", session_id="s1", file_path=history_path)

    try:
        deleted = delete_history_records(user_id="u1", session_id="s1", file_path=history_path)

        assert deleted == 2
        assert load_history_records(user_id="u1", session_id="s1", file_path=history_path) == []
        assert len(load_history_records(user_id="u1", session_id="s2", file_path=history_path, limit=None)) == 1
        assert len(load_history_records(user_id="u2", session_id="s1", file_path=history_path, limit=None)) == 1
        assert list_history_sessions(user_id="u1", file_path=history_path) == ["s2"]
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_delete_history_records_preserves_invalid_lines() -> None:
    test_dir = _make_test_dir()
    history_path = test_dir / "history.jsonl"
    history_path.write_text('{"bad_json": \n', encoding="utf-8")
    append_history_record("user_text", "delete-me", user_id="u1", session_id="s1", file_path=history_path)

    try:
        deleted = delete_history_records(user_id="u1", session_id="s1", file_path=history_path)

        assert deleted == 1
        assert history_path.read_text(encoding="utf-8").strip() == '{"bad_json":'
    finally:
        shutil.rmtree(test_dir, ignore_errors=True)


def test_delete_history_records_requires_filter() -> None:
    with pytest.raises(ValueError):
        delete_history_records(file_path=Path("test/.history_tmp/needs-filter.jsonl"))


def test_list_history_sessions_filters_live_task_metadata(monkeypatch) -> None:
    monkeypatch.setattr(
        history_module,
        "list_session_ids",
        lambda user_id="": ["session_normal", "session_live_task"],
    )
    monkeypatch.setattr(
        history_module,
        "read_session_record",
        lambda user_id="", session_id="": {
            "id": session_id,
            "metadata": {"session_type": "live_task"} if session_id == "session_live_task" else {},
        },
    )
    monkeypatch.setattr(history_module, "_resolve_history_path", lambda **kwargs: Path("test/.history_tmp/missing.jsonl"))

    assert list_history_sessions(user_id="u1") == ["session_normal"]


def test_load_history_records_reads_prompt_only_session(monkeypatch, tmp_path: Path) -> None:
    user_root = tmp_path / "u1"
    monkeypatch.setattr(
        "src.common.session_store.get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )
    monkeypatch.setattr(
        history_module,
        "get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )
    append_system_prompt_history(
        user_id="u1",
        session_id="s1",
        prompt="client instructions",
        source="Realtime Client session.update",
    )

    records = load_history_records(user_id="u1", session_id="s1", limit=None)

    assert len(records) == 1
    assert records[0]["type"] == "system_prompt"
    assert records[0]["text"] == "client instructions"
    assert records[0]["source"] == "Realtime Client session.update"


def test_delete_history_records_cascades_live_tasks_and_task_sessions(monkeypatch, tmp_path: Path) -> None:
    user_root = tmp_path / "u1"

    monkeypatch.setattr(
        history_module,
        "get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )
    monkeypatch.setattr(
        "src.common.session_store.get_user_workspace_subdir",
        lambda user_id, name, create=True: user_root / name,
    )
    monkeypatch.setattr(
        "src.agent.live_agent_queue.get_user_workspace_root",
        lambda user_id, create=True: user_root,
    )

    update_session_metadata(user_id="u1", session_id="session_parent", metadata={"kind": "normal"})
    update_session_metadata(
        user_id="u1",
        session_id="session_child",
        metadata={
            "session_type": "live_task",
            "live_task_id": "task_1",
            "parent_session_id": "session_parent",
        },
    )
    update_session_metadata(user_id="u1", session_id="live_old_task")
    append_history_record("user_text", "hello", user_id="u1", session_id="session_parent")

    task_dir = user_root / "live_tasks" / "task_1"
    task_dir.mkdir(parents=True)
    (task_dir / "state.json").write_text(
        json.dumps(
            {
                "task_id": "task_1",
                "session_id": "session_child",
                "parent_session_id": "session_parent",
            }
        ),
        encoding="utf-8",
    )
    old_task_dir = user_root / "live_tasks" / "task_2"
    old_task_dir.mkdir(parents=True)
    (old_task_dir / "state.json").write_text(
        json.dumps(
            {
                "task_id": "task_2",
                "session_id": "live_old_task",
                "parent_session_id": "session_parent",
            }
        ),
        encoding="utf-8",
    )

    deleted = delete_history_records(user_id="u1", session_id="session_parent")

    assert deleted == 6
    assert not (user_root / "sessions" / "session_parent.json").exists()
    assert not (user_root / "sessions" / "session_child.json").exists()
    assert not (user_root / "sessions" / "live_old_task.json").exists()
    assert not task_dir.exists()
    assert not old_task_dir.exists()
