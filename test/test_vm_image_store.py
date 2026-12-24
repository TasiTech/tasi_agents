import gzip
import hashlib
import io
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.agent.sandbox.vm_image_store import VmImageStore
from test.test_sandbox_image_archive import CONFIG, IMAGE_ID, LAYER, archive, docker_save


@pytest.fixture
def store(tmp_path):
    control = tmp_path / ".sandbox-control"
    control.mkdir()
    return VmImageStore(control)


@pytest.mark.skipif(os.name == "nt", reason="The Docker controller packages images on Linux")
def test_snapshot_seed_is_readable_by_guest_worker(monkeypatch):
    from src.agent.vm import docker_images

    @contextmanager
    def reserve(user, generation):
        yield SimpleNamespace(image=None), "session"

    def command(*args, **kwargs):
        if args[0] == "build":
            marker = Path(args[-1]) / "pins.json"
            assert marker.stat().st_mode & 0o777 == 0o644
            assert json.loads(marker.read_text()) == {"demo": "1"}

    monkeypatch.setattr(docker_images, "_snapshot_pins", lambda *args: {"demo": "1"})
    monkeypatch.setattr(docker_images, "_command", command)
    monkeypatch.setattr(docker_images, "_save_archive", lambda tag, output: output.write(b"archive"))
    backend = SimpleNamespace(image="sha256:" + "a" * 64, deployment="a" * 16)
    old_mask = os.umask(0o077)
    try:
        with docker_images._container_archive(backend, SimpleNamespace(snapshot=reserve), "alice", 1, "sample") as stream:
            assert stream.read() == b"archive"
    finally:
        os.umask(old_mask)


@pytest.mark.parametrize("suffix", [".tar", ".tgz", ".tar.gz"])
def test_vm_store_preserves_exact_archive_and_safe_download_name(store, suffix):
    source = docker_save(modern=True, tags=["reports:latest", "reports:v1"])
    data = source.getvalue() if suffix == ".tar" else gzip.compress(source.getvalue())
    stream = io.BytesIO(data)
    stream.seek(0, os.SEEK_END)
    name = 'C:\\fakepath\\图表";\r\nset-cookie:foo' + suffix
    item = store.upload(stream, name)
    assert not stream.closed
    assert set(item) == {"id", "filename", "size", "tags", "image_ids", "created_at"}
    assert item["id"] == hashlib.sha256(data).hexdigest()
    assert item["image_ids"] == [IMAGE_ID] and item["tags"] == ["reports:latest", "reports:v1"]
    assert item["size"] == len(data)
    assert datetime.fromisoformat(item["created_at"]).utcoffset() == timedelta(0)
    assert re.fullmatch(r"[A-Za-z0-9_.-]+", item["filename"]) and item["filename"].endswith(suffix)
    assert "fakepath" not in item["filename"]
    reloaded = VmImageStore(store.directory.parent)
    assert reloaded.images() == [item]
    with reloaded.export(item["id"]) as (filename, exported):
        assert exported.seekable() and exported.tell() == 0 and exported.read() == data
        assert filename == item["filename"]
    assert exported.closed
    if os.name != "nt":
        for path in [store.directory, *store.directory.rglob("*")]:
            assert path.stat().st_mode & 0o077 == 0
    reloaded.delete(item["id"])
    assert not list(store.directory.iterdir()) and not store.images()
    with pytest.raises(ValueError):
        with store.export(item["id"]):
            pytest.fail("Deleted image returned")
    with pytest.raises(ValueError):
        store.delete(item["id"])


def test_vm_multi_image_archive_and_distinct_archive_identity(store):
    other = json.dumps({**json.loads(CONFIG), "architecture": "amd64"}).encode()
    manifest = [
        {"Config": "a.json", "Layers": ["shared.tar"], "RepoTags": ["demo:v1"]},
        {"Config": "b.json", "Layers": ["shared.tar"], "RepoTags": ["demo:v1", "demo:v2"]},
    ]
    stream = archive([("manifest.json", json.dumps(manifest).encode()), ("shared.tar", LAYER),
                      ("a.json", CONFIG), ("b.json", other)])
    item = store.upload(stream, "team.tar")
    assert item["image_ids"] == [IMAGE_ID, "sha256:" + hashlib.sha256(other).hexdigest()]
    assert item["tags"] == ["demo:v1", "demo:v2"]
    compressed = store.upload(io.BytesIO(gzip.compress(stream.getvalue())), "team.tgz")
    assert compressed["id"] != item["id"]
    store.delete(item["id"])
    assert store.images() == [compressed]


def test_vm_parallel_uploads_are_atomic_and_deduplicated(store):
    def upload(i):
        return VmImageStore(store.directory.parent).upload(docker_save(), f"copy{i}.tar")

    with ThreadPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(upload, range(10)))
    assert results == [results[0]] * 10
    assert store.images() == results[:1] and results[0]["tags"] == []
    assert {p.name for p in store.directory.iterdir()} == {results[0]["id"]}


def test_vm_rejects_bad_input_and_cleans_staging(store, monkeypatch):
    for source, name in [(docker_save(), "file.zip"), (io.BytesIO(b"invalid"), "bad.tar"),
                         (docker_save(extra=[("link", None)]), "link.tar")]:
        with pytest.raises(ValueError):
            store.upload(source, name)
    monkeypatch.setenv("TASI_SANDBOX_MAX_IMAGE_BYTES", "1024")
    with pytest.raises(ValueError, match="size limit"):
        store.upload(docker_save(), "large.tar")
    with pytest.raises(ValueError, match="Expanded"):
        store.upload(io.BytesIO(gzip.compress(docker_save().getvalue())), "large.tgz")
    assert not list(store.directory.iterdir())


def test_vm_failed_publish_leaves_no_partial_archive(store, monkeypatch):
    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(ValueError):
        store.upload(docker_save(), "partial.tar")
    assert not list(store.directory.iterdir())


def test_vm_refuses_invalid_ids_and_damaged_archives(store):
    item = store.upload(docker_save(), "demo.tar")
    for invalid in ("../" + item["id"], "A" * 64, item["id"][:-1], "", "sha256:" + item["id"]):
        with pytest.raises(ValueError):
            store.delete(invalid)
        with pytest.raises(ValueError):
            with store.export(invalid):
                pytest.fail("Invalid ID returned data")
    folder = store.directory / item["id"]
    with (folder / "archive").open("r+b") as file:
        file.write(b"corrupt")
    with pytest.raises(ValueError, match="checksum"):
        with store.export(item["id"]):
            pytest.fail("Corrupt archive returned")
    with pytest.raises(ValueError, match="checksum"):
        store.upload(docker_save(), "duplicate.tar")
    store.delete(item["id"])


def test_vm_export_rechecks_stored_download_name(store):
    item = store.upload(docker_save(), "demo.tar")
    item["filename"] = 'demo.tar"\r\nSet-Cookie:x.tar'
    (store.directory / item["id"] / "metadata.json").write_text(json.dumps(item), encoding="utf-8")
    with pytest.raises(ValueError, match="metadata"):
        with store.export(item["id"]):
            pytest.fail("Invalid download name returned")


def test_vm_refuses_external_links(store, tmp_path):
    item = store.upload(docker_save(), "demo.tar")
    folder = store.directory / item["id"]
    outside = tmp_path / "external"
    try:
        outside.hardlink_to(folder / "archive")
    except PermissionError:
        pytest.skip("This environment forbids creating hard links")
    with pytest.raises(ValueError, match="links"):
        store.images()
    with pytest.raises(ValueError, match="links"):
        store.delete(item["id"])
    with pytest.raises(ValueError, match="links"):
        with store.export(item["id"]):
            pytest.fail("Linked archive returned")
    assert outside.read_bytes() == (folder / "archive").read_bytes()


def test_vm_refuses_linked_storage(tmp_path):
    control = tmp_path / ".sandbox-control"
    control.mkdir()
    target = tmp_path / "external"
    target.mkdir()
    try:
        (control / "vm-images").symlink_to(target, target_is_directory=True)
    except OSError:
        pytest.skip("Creating symbolic links requires elevated rights on this platform")
    with pytest.raises(ValueError):
        VmImageStore(control)
    assert not list(target.iterdir())
