"""Exercise the deployment inventory and Docker SDK boundary without a running daemon."""

import json
import tarfile
from unittest.mock import Mock

import pytest
from docker.errors import ImageNotFound, NotFound

from src.agent.sandbox import docker_backend, service
from src.agent.sandbox.environment_image import SEED_LABEL
from src.agent.sandbox.models import SandboxSettings
from test.test_sandbox import sandbox
from test.test_sandbox_image_archive import CONFIG_DIGEST, IMAGE_ID, archive, docker_save


@pytest.fixture
def engine(monkeypatch):
    monkeypatch.delenv("TASI_SANDBOX_HOST_WORKSPACE_BASE", raising=False)
    api = Mock()
    api.containers.list.return_value = []
    api.images.list.side_effect = AssertionError("Must not list host images")
    api.private_tag = f"tasi-sandbox-{docker_backend.deployment_id()}:{CONFIG_DIGEST}"
    api.uploaded_image = Mock(id=IMAGE_ID, tags=["host:private"], attrs={"Size": 123, "Created": "today"})
    api.uploaded_image.save.return_value = [docker_save(tags=["host:private"]).read()]
    available = {}

    def load(stream):
        with tarfile.open(fileobj=stream) as tar:
            manifest, = json.load(tar.extractfile("manifest.json"))
            assert manifest["RepoTags"] == [api.private_tag]
        available[api.private_tag] = api.uploaded_image
        return [api.uploaded_image]

    def get(reference):
        if reference not in available:
            raise ImageNotFound(reference)
        return available[reference]

    api.images.load.side_effect = load
    api.images.get.side_effect = get
    api.images.remove.side_effect = lambda reference, **kwargs: available.pop(reference)
    monkeypatch.setattr(docker_backend, "client", lambda: api)
    return api


def test_catalog_survives_restart_and_excludes_host_aliases_and_legacy_records(sandbox, engine, monkeypatch):
    runtime, values = sandbox
    values["system:sandbox:images"] = [IMAGE_ID, "sha256:" + "b" * 64]
    assert runtime.images() == []
    runtime.load_image(docker_save(tags=["python:1"]))
    runtime.load_image(docker_save(tags=["python:1", "python:latest"]))
    expected = [{"id": IMAGE_ID, "tags": ["python:1", "python:latest"], "size": 123, "created_at": "today",
                 "source": "upload", "managed": True}]
    monkeypatch.setattr(docker_backend, "client", lambda: pytest.fail("Listing the catalog contacted Docker"))
    assert service.SandboxService().images() == expected


def test_delete_only_removes_private_tag_and_protects_selected_and_in_use_images(sandbox, engine):
    runtime, values = sandbox
    runtime.load_image(docker_save(tags=["public:latest"]))
    values[service.SETTINGS_KEY] = SandboxSettings(mode="docker", image=IMAGE_ID).model_dump()
    with pytest.raises(ValueError, match="configured"):
        runtime.delete_image(IMAGE_ID)
    values.pop(service.SETTINGS_KEY)
    engine.containers.list.return_value = [Mock(attrs={"Image": IMAGE_ID})]
    with pytest.raises(ValueError, match="instances"):
        runtime.delete_image(IMAGE_ID)
    engine.images.remove.assert_not_called()
    engine.containers.list.return_value = []
    runtime.delete_image(IMAGE_ID)
    engine.images.remove.assert_called_once_with(engine.private_tag, force=False, noprune=True)
    assert runtime.images() == []


def test_partial_load_failure_removes_only_new_tag_and_can_be_retried(sandbox, engine):
    runtime, _ = sandbox
    load = engine.images.load.side_effect

    def interrupted(stream):
        load(stream)
        raise RuntimeError("load interrupted")

    engine.images.load.side_effect = interrupted
    with pytest.raises(RuntimeError, match="interrupted"):
        runtime.load_image(docker_save())
    engine.images.remove.assert_called_once_with(engine.private_tag, force=False, noprune=True)
    assert runtime.images() == []
    engine.images.load.side_effect = load
    runtime.load_image(docker_save())
    assert [item["id"] for item in runtime.images()] == [IMAGE_ID]


def test_export_preserves_only_uploaded_names_and_closes_stream(sandbox, engine):
    runtime, _ = sandbox
    tags = ["demo.test:5000/python/report:v1"]
    runtime.load_image(docker_save(tags=tags))
    with runtime.export_image(IMAGE_ID) as (filename, stream):
        assert filename == "demo.test-5000-python-report-v1.tar"
        with tarfile.open(fileobj=stream) as tar:
            manifest, = json.load(tar.extractfile("manifest.json"))
            assert manifest["RepoTags"] == tags
        stream.seek(0)
        assert runtime.load_image(stream) == runtime.images()
    assert stream.closed
    engine.uploaded_image.save.assert_called_once_with(named=False)


def test_tag_reassigned_to_another_image_is_never_exported_or_deleted(sandbox, engine):
    runtime, _ = sandbox
    runtime.load_image(docker_save())
    engine.uploaded_image.id = "sha256:" + "f" * 64
    with pytest.raises(ValueError, match="has changed"):
        with runtime.export_image(IMAGE_ID):
            pytest.fail("Exported an image outside this deployment")
    with pytest.raises(ValueError, match="has changed"):
        runtime.delete_image(IMAGE_ID)
    engine.uploaded_image.save.assert_not_called()
    engine.images.remove.assert_not_called()


@pytest.fixture
def instance(sandbox, engine):
    runtime, _ = sandbox
    workspace = runtime.workspace("alice")
    labels = {
        docker_backend.MANAGED: "1", docker_backend.DEPLOYMENT: docker_backend.deployment_id(),
        docker_backend.OWNER: "alice", "tasi.sandbox.image_id": IMAGE_ID,
        "tasi.sandbox.workspace": docker_backend.workspace_id(workspace),
    }
    mount = {"Destination": "/workspace", "Type": "bind", "Source": str(workspace)}
    container = Mock(labels=labels, status="exited", attrs={"Image": IMAGE_ID, "Mounts": [mount]})

    def get_archive(path):
        if path != "/workspace/.venv":
            raise NotFound(path)
        return [archive([(".venv/bin/demo", b"demo"), (".venv/.env", b"ignored")]).read()], {}

    container.get_archive.side_effect = get_archive
    engine.containers.get.return_value = container
    runtime.load_image(docker_save(tags=["base:latest"]))
    return container


@pytest.mark.parametrize("label", [
    docker_backend.MANAGED, docker_backend.DEPLOYMENT, docker_backend.OWNER,
    "tasi.sandbox.workspace", "tasi.sandbox.image_id",
])
def test_snapshot_rejects_wrong_deployment_owner_workspace_or_base(sandbox, engine, instance, label):
    runtime, _ = sandbox
    instance.labels[label] = "other"
    with pytest.raises(ValueError):
        runtime.save_instance_image("sandbox-1", "report:v1")
    instance.get_archive.assert_not_called()
    engine.containers.create.assert_not_called()


def test_snapshot_requires_a_stopped_instance_and_an_idle_workspace(sandbox, engine, instance):
    runtime, _ = sandbox
    with pytest.raises(ValueError, match="workspace changed"):
        runtime.save_instance_image("sandbox-1", "report:v1", "0" * 24)
    instance.status = "running"
    with pytest.raises(ValueError, match="Stop"):
        runtime.save_instance_image("sandbox-1", "report:v1")
    instance.status = "exited"
    with runtime.execution_queue().reserve_snapshot(runtime.workspace("alice")):
        with pytest.raises(ValueError, match="in use"):
            runtime.save_instance_image("sandbox-1", "report:v1")
    engine.containers.create.assert_not_called()


def test_snapshot_failure_releases_workspace_and_staging_container(sandbox, engine, instance):
    runtime, _ = sandbox
    staging = engine.containers.create.return_value
    staging.put_archive.return_value = False
    with pytest.raises(ValueError, match="package"):
        runtime.save_instance_image("sandbox-1", "reports")
    staging.remove.assert_called_once_with(v=True)
    staging.commit.assert_not_called()
    with runtime.execution_queue().reserve_snapshot(runtime.workspace("alice")):
        assert [item["id"] for item in runtime.images()] == [IMAGE_ID]


def test_snapshot_packages_only_dependencies_in_a_clean_container(sandbox, engine, instance):
    runtime, _ = sandbox
    snapshot = Mock(id="sha256:" + "e" * 64, attrs={"Size": 321, "Created": "now"})
    staging = engine.containers.create.return_value
    staging.commit.return_value = snapshot

    def check_contents(path, stream):
        assert path == "/"
        with tarfile.open(fileobj=stream) as tar:
            link = tar.getmember("workspace/.venv")
            assert link.issym() and link.linkname.startswith("/tasi-env-") and link.linkname.endswith("/.venv")
            executable = link.linkname.lstrip("/") + "/bin/demo"
            assert [member.name for member in tar if member.isfile()] == [executable]
            assert tar.extractfile(executable).read() == b"demo"
        return True

    staging.put_archive.side_effect = check_contents
    result = runtime.save_instance_image("sandbox-1", "report")
    assert result["source"] == "snapshot" and result["tags"] == ["report:latest"]
    assert result in runtime.images()
    assert {call.args[0] for call in instance.get_archive.call_args_list} == {
        "/workspace/.venv", "/workspace/node_modules", "/workspace/deps",
    }
    engine.containers.create.assert_called_once_with(IMAGE_ID, network_mode="none")
    changes = staging.commit.call_args.kwargs["changes"]
    assert any(change.startswith(f"LABEL {SEED_LABEL}=tasi-env-") for change in changes)
    assert "WORKDIR /workspace" in changes
    assert any(change.startswith("ENV PATH=/workspace/.venv/bin:/workspace/node_modules/.bin:") for change in changes)
    assert any(change.startswith("ENV PYTHONPATH=/workspace/deps") for change in changes)
    snapshot.tag.assert_called_once_with("tasi-sandbox-" + docker_backend.deployment_id(), tag="e" * 64)
    staging.remove.assert_called_once_with(v=True)
    with pytest.raises(ValueError, match="in use"):
        runtime.save_instance_image("sandbox-1", "report:latest")
    staging.commit.assert_called_once()
