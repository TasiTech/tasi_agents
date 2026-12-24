"""VM-mode archives work with neither a VM node nor a host Docker connection."""
import gzip
import hashlib

import pytest

from src.agent.sandbox import docker_backend
from src.agent.sandbox.image_store import ImageStore
from src.agent.vm import wire
from src.common.config import g_config
from test.test_api_security import login, server
from test.test_sandbox_image_archive import docker_save, IMAGE_ID


BASE = "/sandbox/vm/images"
BINARY = {"Content-Type": "application/octet-stream"}


@pytest.fixture
def offline(server, tmp_path, monkeypatch):
    monkeypatch.setenv("TASI_REQUIRE_VM", "true")
    for key in ("HOST", "PORT", "CA", "CERT", "KEY", "USERS"):
        monkeypatch.delenv("TASI_VM_" + key, raising=False)
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    def forbidden(*args, **kwargs):
        pytest.fail("Offline image management must not contact a runtime")
    monkeypatch.setattr(docker_backend, "client", forbidden)
    monkeypatch.setattr(docker_backend, "policy_client", forbidden)
    monkeypatch.setattr(wire, "connect", forbidden)
    return server[0]


def test_archive_round_trip_and_read_only_legacy_history(offline, tmp_path):
    client = offline
    admin = login(client, "admin")
    assert client.get(BASE, headers=admin).json() == {"images": [], "legacy_images": []}
    folder = tmp_path / ".sandbox-control"
    assert not (folder / "images.sqlite3").exists()
    assert not (folder / "executions.sqlite3").exists()
    with ImageStore(folder).connect(write=True) as db:
        for key, source in (("saved", "snapshot"), ("uploaded", "upload"), ("other", "unmanaged")):
            db.execute("INSERT INTO images VALUES (?,?,?,?,?,?)", (key, '["old:v1"]', 12, "", source, key))
    payload = gzip.compress(docker_save(modern=True, tags=["reports:v1"]).getvalue())
    archive_id = hashlib.sha256(payload).hexdigest()
    path = BASE + "/upload?filename=reports.tar.gz"
    response = client.post(path, headers={**admin, **BINARY}, content=payload)
    assert response.status_code == 200, response.text
    item = response.json()["image"]
    assert item["id"] == archive_id and item["image_ids"] == [IMAGE_ID]
    assert item["tags"] == ["reports:v1"] and item["size"] == len(payload)
    result = client.get(BASE, headers=admin).json()
    assert result["images"] == [item]
    assert [r["id"] for r in result["legacy_images"]] == ["uploaded", "saved"]
    assert client.get("/sandbox/images", headers=admin).status_code == 409
    assert client.post("/sandbox/images/upload", headers={**admin, **BINARY}, content=payload).status_code == 409
    assert client.post(BASE + "/delete", headers=admin, json={"reference": "saved"}).status_code == 400
    url = f"{BASE}/{archive_id}/export"
    download = client.get(url, headers=admin)
    assert download.content == payload
    assert download.headers["content-disposition"] == 'attachment; filename="reports.tar.gz"'
    assert download.headers["content-type"] == "application/gzip"
    assert client.post(BASE + "/delete", headers=admin, json={"reference": archive_id}).json() == {"deleted": archive_id}
    assert client.get(url, headers=admin).status_code == 400
    assert client.get(BASE, headers=admin).json() == {"images": [], "legacy_images": result["legacy_images"]}


def test_archive_requires_admin_and_vm_mode(offline, tmp_path, monkeypatch):
    client = offline
    assert client.get(BASE).status_code == 401
    for user, status in (("alice", 403), ("admin", 409)):
        if user == "admin":
            monkeypatch.setenv("TASI_REQUIRE_VM", "false")
            monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
        headers = login(client, user)
        assert client.get(BASE, headers=headers).status_code == status
        assert client.get(BASE + "/id/export", headers=headers).status_code == status
        assert client.post(BASE + "/upload", headers={**headers, **BINARY}, content=b"x").status_code == status
        assert client.post(BASE + "/delete", headers=headers, json={"reference": "id"}).status_code == status
    assert not (tmp_path / ".sandbox-control").exists()


def test_archive_rejects_invalid_or_oversize_uploads(offline, monkeypatch):
    admin = {**login(offline, "admin"), **BINARY}
    path = BASE + "/upload?filename="
    for name, payload in (("empty.tar", b""), ("wrong.exe", b"x"), ("bad.tar", b"not a tar")):
        assert offline.post(path + name, headers=admin, content=payload).status_code == 400
    monkeypatch.setenv("TASI_SANDBOX_MAX_IMAGE_BYTES", "4")
    assert offline.post(path + "large.tar", headers=admin, content=b"12345").status_code == 413
    assert offline.get(BASE, headers=admin).json()["images"] == []


def test_saved_container_is_in_managed_library(offline, monkeypatch):
    monkeypatch.setenv("TASI_EXECUTION_BACKEND", "docker")
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "false")
    payload = gzip.compress(docker_save(modern=True, tags=["snapshot:tools"]).getvalue())

    def snapshot(owner, generation, reference, stream, limit):
        assert (owner, generation, reference) == ("alice", 2, "tools-v1")
        stream.write(payload)
        stream.seek(0)

    monkeypatch.setattr(wire, "snapshot_image", snapshot)
    route = "/sandbox/vms/save-image"
    body = {"user_id": "alice", "generation": 2, "reference": "tools-v1"}
    assert offline.post(route, headers=login(offline, "alice"), json=body).status_code == 403
    admin = login(offline, "admin")
    response = offline.post(route, headers=admin, json=body)
    assert response.status_code == 200, response.text
    image = response.json()["image"]
    assert image["source"] == "snapshot" and image["filename"] == "tools-v1.tar.gz"
    assert offline.get(BASE, headers=admin).json()["images"] == [image]
    assert offline.get(f"{BASE}/{image['id']}/export", headers=admin).content == payload
