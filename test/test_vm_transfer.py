"""The worker and API exchange only bounded session files, never directories."""

import base64
import asyncio
import hashlib
import os
from types import SimpleNamespace

import pytest

from src.agent.sandbox import sandbox_service
from src.agent.sandbox.files import WorkspaceFiles, attachment_path
from src.agent.sandbox.models import SandboxSettings
from src.agent.vm import transfer
from src.agent.vm.transfer import GuestFiles, PlatformFiles
from src.agent.vm.wire import MAX_LINE, encode


@pytest.fixture
def store(tmp_path, monkeypatch):
    from src.agent.vm import settings
    from src.common.config import g_config
    from src.common.data_base import SQLiteClient

    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "platform")})
    monkeypatch.setattr(sandbox_service, "settings", lambda: SandboxSettings())
    # A developer's saved node policy takes priority over environment defaults.
    db = SQLiteClient(str(tmp_path / "vm-policy.db"))
    monkeypatch.setattr(settings, "_store", lambda: db)
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    monkeypatch.setenv("TASI_VM_USERS", "alice")
    return WorkspaceFiles(sandbox_service.execution_queue())


def packet(data=b"abc", name="answer.txt", kind="artifact"):
    return {"type": kind, "relative_path": name, "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data), "offset": 0, "data": base64.b64encode(data).decode()}


def test_explicit_file_delivery_commits_only_the_selected_snapshot(tmp_path, store, monkeypatch):
    from src.agent.vm import bridge
    from src.agent.vm.workspace_tools import PresentFilesTool

    root = tmp_path / "guest"
    (root / "outputs").mkdir(parents=True)
    (root / "downloads").mkdir()
    root.joinpath("outputs/report.html").write_bytes(b"<h1>Approved</h1>")
    root.joinpath("downloads/source.txt").write_text("source", encoding="utf-8")
    with PlatformFiles("alice", "s", "selected") as platform, GuestFiles(root) as guest:
        guest.snapshot()
        monkeypatch.setattr(bridge, "channel", SimpleNamespace(files=guest))
        tool = PresentFilesTool()
        for paths in (["downloads/source.txt"], ["../report.html"], ["outputs/missing.html"]):
            assert not asyncio.run(tool.execute(paths)).success
        assert asyncio.run(tool.execute(["outputs/report.html"])).success
        assert not asyncio.run(tool.execute(["outputs/report.html", "outputs/report.html"])).success
        root.joinpath("outputs/report.html").write_bytes(b"<h1>Later draft</h1>")
        root.joinpath("outputs/scratch.txt").touch()
        frames = list(guest.outputs())
        assert frames == [packet(b"<h1>Approved</h1>", "outputs/report.html")]
        for frame in frames:
            platform.receive(frame)
        artifact, = platform.commit()
    assert artifact["filename"] == "report.html"
    assert "/file/download?" in artifact["download_url"]
    assert store.list("alice", "s") == [artifact]
    assert not store.list("bob", "s")


def test_restore_attachments_and_commit_only_changes(tmp_path, store, monkeypatch):
    from src.agent.vm import attachments
    from src.common.history import append_history_record

    source = tmp_path / "platform" / "alice" / "docs" / "data.csv"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"input" * 300000)
    info = {"doc_name": "data.csv", "doc_location": str(source), "doc_store_mode": "local", "user_id": "alice",
            "doc_id": "doc-1", "size": source.stat().st_size, "doc_hash": hashlib.md5(source.read_bytes()).hexdigest()}
    append_history_record("session_context", "legacy", user_id="alice", session_id="s", extra={"doc_ids": ["doc-1"]})
    monkeypatch.setattr(attachments, "database_client", SimpleNamespace(hget=lambda *args: info))
    root = tmp_path / "guest"
    (root / "downloads").mkdir(parents=True)
    (root / "outputs").mkdir()
    for index in range(260):
        (root / "downloads" / f"cached-{index}.txt").touch()
    with PlatformFiles("alice", "s", "run-1") as platform, GuestFiles(root) as guest:
        inputs = list(platform.inputs())
        assert len(inputs) == 3
        for item in inputs:
            assert str(source) not in str(item)
            assert len(encode({"type": "reply", "value": item})) < MAX_LINE
            guest.receive(item)
        guest.snapshot()
        assert (root / attachment_path("doc-1", "data.csv")).read_bytes() == source.read_bytes()
        assert guest.paths == [attachment_path("doc-1", "data.csv")]
        (root / "attachments" / "scratch.txt").write_bytes(b"never return")
        (root / "报表.txt").write_bytes(source.read_bytes())
        (root / "outputs" / "empty.csv").touch()
        (root / "downloads" / "source.csv").write_bytes(b"downloaded")
        (root / ".private").write_bytes(b"unshared")
        generated = list(guest.outputs())
        assert len(generated) == 4
        for message in generated:
            assert len(encode(message)) < MAX_LINE
            platform.receive(message)
        assert store.list("alice", "s") == []
        expected = platform.commit()
    assert {item["filename"] for item in expected} == {"报表.txt", "empty.csv"}
    assert {item["relative_path"] for item in expected} == {"报表.txt", "outputs/empty.csv"}
    assert (root / "downloads" / "source.csv").read_bytes() == b"downloaded"
    assert store.list("alice", "s") == expected
    assert not store.list("alice", "another") and not store.list("bob", "s")
    assert not list(store.queue.path.parent.glob("vm-io-*"))
    other = tmp_path / "fresh"
    (other / "outputs").mkdir(parents=True)
    (other / "outputs" / "empty.csv").write_bytes(b"newer")
    with PlatformFiles("alice", "s", "run-2") as platform, GuestFiles(other) as guest:
        for item in platform.inputs():
            guest.receive(item)
        guest.snapshot()
        assert (other / "报表.txt").read_bytes() == source.read_bytes()
        assert (other / "outputs" / "empty.csv").read_bytes() == b"newer"
        assert not (other / "downloads").exists()
        assert not list(guest.outputs())


@pytest.mark.parametrize("name", ["../a", "/a", ".secret", "inner//name", "a\\b", "x/./z", "c:/x",
                                  "file:part", "a/../x", "a/b.", "aux", "deps/x", "venv/install",
                                  "attachments/duplicate.csv"])
def test_invalid_virtual_paths(name, store):
    with PlatformFiles("u", "s", "r") as platform, pytest.raises(ValueError):
        platform.receive(packet(name=name))


def test_reject_invalid_or_unfinished_transfer(store):
    for value in ({"offset": 1}, {"data": "?"}, {"data": ""}, {"size": True}, {"sha256": "a" * 64},
                  {"size": 32 * 1024**2 + 1}, {"user_id": "another"}, {"type": "input"}):
        with PlatformFiles("u", "s", "r") as platform, pytest.raises(ValueError):
            platform.receive({**packet(), **value})
    with PlatformFiles("u", "s", "r") as platform:
        platform.receive({**packet(data=b"x" * transfer._CHUNK), "size": transfer._CHUNK + 1})
        with pytest.raises(ValueError, match="Incomplete"):
            platform.commit()
    with PlatformFiles("u", "s", "r") as platform:
        platform.receive(packet())
        with pytest.raises(ValueError, match="duplicated"):
            platform.receive(packet())
    assert not store.list("u", "s")


def test_budgets_both_directions(tmp_path, monkeypatch, store):
    monkeypatch.setattr(transfer, "_TOTAL", 5)
    with PlatformFiles("u", "s", "r") as platform:
        platform.receive(packet())
        with pytest.raises(ValueError, match="limits"):
            platform.receive(packet(name="two"))
    monkeypatch.setattr(transfer, "_MAX_FILES", 1)
    with GuestFiles(tmp_path) as guest:
        guest.receive(packet(kind="input"))
        with pytest.raises(ValueError, match="limits"):
            guest.receive(packet(name="second", data=b"", kind="input"))
    assert not store.list("u", "s")


def test_guest_rejects_existing_hard_link_and_no_snapshot(tmp_path, monkeypatch):
    (tmp_path / "protected").write_bytes(b"source")
    try:
        os.link(tmp_path / "protected", tmp_path / "answer.txt")
    except PermissionError:
        # Restricted Windows test hosts cannot create links. Model the same
        # descriptor metadata returned by a file with two names.
        (tmp_path / "answer.txt").write_bytes(b"source")
        original = os.fstat
        monkeypatch.setattr(os, "fstat", lambda fd: SimpleNamespace(st_mode=original(fd).st_mode, st_nlink=2))
    with GuestFiles(tmp_path) as guest:
        with pytest.raises(ValueError):
            guest.receive(packet(kind="input"))
        with pytest.raises(ValueError, match="snapshot"):
            list(guest.outputs())
    assert (tmp_path / "protected").read_bytes() == b"source"
