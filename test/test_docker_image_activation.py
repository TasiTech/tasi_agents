"""Administrator activation, rollback and image import boundaries."""
import asyncio
import hashlib
import io
import json
import tarfile
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.agent import vm
from src.agent.sandbox.image_archive import prepare_upload
from src.agent.vm import docker_images, settings, wire
from src.agent.vm.docker_backend import DockerBackend, DOCKER_ARGS, KATA_ARGS
from src.agent.vm.resources import DEFAULT_RESOURCES
from src.common import g_config
from test.test_api_security import login
from test.test_docker_execution import docker_mode, server, web
from test.test_sandbox_image_archive import archive, LAYER, CONFIG


def _archive():
    config = {**json.loads(CONFIG), "architecture": "amd64", "config": {
        "Entrypoint": ["original"], "OnBuild": ["RUN placeholder"],
        "Volumes": {"/tmp": {}}, "Env": ["EXAMPLE=example"], "Labels": {"original": "1"}}}
    manifest = [{"Config": "config.json", "Layers": ["layer.tar"], "RepoTags": ["original:tag"]}]
    return archive([("config.json", json.dumps(config).encode()), ("layer.tar", LAYER),
                    ("manifest.json", json.dumps(manifest).encode())])


def test_import_keeps_layers_without_image_commands_or_tags():
    with prepare_upload(_archive(), "private", runtime_base=True) as (stream, entries):
        with tarfile.open(fileobj=stream) as tar:
            item, = json.load(tar.extractfile("manifest.json"))
            config = json.load(tar.extractfile(item["Config"]))
            assert set(config["config"]) == {"Labels"}
            assert "original" not in config["config"]["Labels"]
            assert item["RepoTags"] == ["private:" + entries[0]["id"][7:]]
            assert tar.extractfile(item["Layers"][0]).read() == LAYER


def test_docker_policy_is_admin_only_persistent_and_bounded(web, monkeypatch):
    client, _ = web
    admin, user = login(client, "admin"), login(client, "alice")
    url = "/sandbox/vm/execution"
    caps = {"gpu_count": 2, "network": True}
    monkeypatch.setattr(wire, "admin", lambda op: True if op == "isolation" else {
        "runtimes": ["docker", "native"], "docker_capabilities": caps})
    current = settings.execution()
    policy = dict(gpu_count=1, network=False, user="root")
    body = {**current.model_dump(), "docker": policy}
    assert client.put(url, json=body, headers=user).status_code == 403
    for patch in ({"gpu_count": -1}, {"gpu_count": True}, {"gpu_count": 3}, {"user": "nobody"},
                  {"network": "false"}, {"devices": ["/dev/sda"]}):
        bad = {**body, "docker": {**policy, **patch}}
        assert client.put(url, json=bad, headers=admin).status_code == 422
    assert client.put(url, json=body, headers=admin).status_code == 200
    saved = settings.execution()
    assert saved.run_fields() == {"type": "run_docker", "docker": policy}
    assert saved.model_copy(update={"runtime":"native"}).run_fields() == {"type":"run_native"}
    assert saved.model_copy(update={"archive_id":"b"*64}).run_fields()["archive_id"] == "b"*64
    caps["network"] = False
    bad = {**saved.model_dump(), "docker": {**policy, "network":True}}
    assert client.put(url, json=bad, headers=admin).status_code == 422
    assert client.put(url, json=saved.model_dump(exclude={"docker"}), headers=admin).status_code == 200
    assert settings.execution().docker == policy


def test_ssh_is_admin_only_opt_in_and_requires_a_capable_network(web, monkeypatch):
    client, _ = web
    admin, user = login(client, "admin"), login(client, "alice")
    url = "/sandbox/vm/execution"
    caps = dict(gpu_count=0, network=True)
    monkeypatch.setattr(wire, "admin", lambda op: True if op == "isolation" else {
        "runtimes": ["docker"], "docker_capabilities": caps})
    policy = dict(user="agent", network=True, gpu_count=0, ssh=True)
    body = {**settings.execution().model_dump(), "docker": policy}
    assert client.put(url, json=body, headers=user).status_code == 403
    assert client.put(url, json=body, headers=admin).status_code == 422
    caps["ssh"] = True
    for patch in ({"network": False}, {"ssh": 1}, {"ssh": "false"}, {"ssh": None}):
        assert client.put(url, json={**body, "docker": {**policy, **patch}}, headers=admin).status_code == 422
    assert client.put(url, json=body, headers=admin).status_code == 200
    saved = settings.execution()
    assert saved.run_fields()["docker"] == policy
    disabled = {**saved.model_dump(), "docker": {**policy, "ssh": False}}
    assert client.put(url, json=disabled, headers=admin).status_code == 200
    assert not settings.execution().docker.get("ssh")


def test_private_access_is_admin_only_and_requires_valid_networks(web, monkeypatch):
    client, _ = web
    admin, user = login(client, "admin"), login(client, "alice")
    url = "/sandbox/vm/execution"
    caps = {"gpu_count": 0, "network": True, "private_network": True}
    monkeypatch.setattr(wire, "admin", lambda op: True if op == "isolation" else {
        "runtimes": ["docker"], "docker_capabilities": caps})
    policy = dict(gpu_count=0, network=True, user="agent", private_network=True,
                  private_networks=["192.168.2.10", "172.18.0.0/16", "10.0.0.0/8"])
    body = {**settings.execution().model_dump(), "docker": policy}
    assert client.put(url, json=body, headers=user).status_code == 403
    port_policy = {**policy, "private_networks": [*policy["private_networks"], "192.168.12.48:62000-62010"]}
    assert client.put(url, json={**body, "docker": port_policy}, headers=admin).status_code == 422
    caps["private_network"] = False
    assert client.put(url, json=body, headers=admin).status_code == 422
    caps["private_network"] = True
    caps["private_endpoints"] = True
    for bad in ([], "10.0.0.1", [1], ["0.0.0.0/0"], ["127.0.0.1"], ["169.254.169.254"],
                ["8.8.8.8"], ["172.32.0.0/16"], ["10.0.0.1/24"], ["192.168.0.1:8080-8070"],
                ["192.168.0.1:0"], ["192.168.0.1:1-65536"], ["127.0.0.1:62003"],
                ["10.0.0.0/7"], ["10.1.1.2"] * 129, ["::1"], ["example.org"]):
        assert client.put(url, json={**body, "docker": {**policy, "private_networks": bad}}, headers=admin).status_code == 422
    for patch in ({"network": False}, {"private_network": "true"}):
        assert client.put(url, json={**body, "docker": {**policy, **patch}}, headers=admin).status_code == 422
    assert client.put(url, json={**body, "docker": port_policy}, headers=admin).status_code == 200
    saved = settings.execution()
    assert saved.run_fields()["docker"] == port_policy
    disabled = {**port_policy, "private_network": False}
    assert client.put(url, json={**saved.model_dump(), "docker": disabled}, headers=admin).status_code == 200
    assert settings.execution().docker == disabled


@pytest.mark.parametrize("sandbox_mode", ["kata", "docker"])
def test_select_verified_upload_and_restore_system_default(web, tmp_path, monkeypatch, sandbox_mode):
    client, db = web
    admin, user = login(client, "admin"), login(client, "alice")
    monkeypatch.setenv("TASI_DOCKER_RUNTIME", sandbox_mode)
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    monkeypatch.setattr(wire, "admin", lambda op: True if op == "isolation" else {
        "isolation_ready": True, "runtimes": ["docker"], "resource_caps": DEFAULT_RESOURCES})
    data = _archive().getvalue()
    key = hashlib.sha256(data).hexdigest()
    url = "/sandbox/vm/execution"
    upload = "/sandbox/vm/images/upload?filename=test.tar"
    remove = "/sandbox/vm/images/delete"
    body = {"runtime": "docker", "revision": "1" * 32, "resources": None}
    db.set(settings._execution_key(), dict(body))
    policy = {**body, "archive_id": key}
    prepare = Mock(side_effect=lambda ref, stream: (ref, stream.read()))
    monkeypatch.setattr(wire, "prepare_image", prepare)
    assert client.put(url, json=policy, headers=user).status_code == 403
    assert client.put(url, json=policy, headers=admin).status_code == 422
    assert client.post(upload, content=data, headers={**admin, "Content-Type": "application/octet-stream"}).status_code == 200
    prepare.assert_not_called()
    resp = client.put(url, json=policy, headers=admin)
    assert resp.status_code == 200, resp.text
    assert prepare.call_count == 1 and prepare.call_args.args[0] == key
    active = resp.json()["vm_execution"]
    assert active["archive_id"] == key
    assert settings.execution().run_fields() == {"type": "run_image", "archive_id": key}
    assert client.put(url, json=policy, headers=admin).status_code == 409
    assert client.post(remove, headers=admin, json={"reference": key}).status_code == 409
    # A pre-upgrade UI saving resources must not reset the active image.
    older = {k: v for k, v in active.items() if k != "archive_id"}
    sized = client.put(url, json={**older, "resources": DEFAULT_RESOURCES}, headers=admin)
    active = sized.json()["vm_execution"]
    assert settings.execution().run_fields() == {"type": "run_image", "archive_id": key, "resources": DEFAULT_RESOURCES}
    for error, code in [(ValueError("internal"), 422), (OSError("internal"), 503)]:
        prepare.side_effect = error
        resp = client.put(url, json={**active, "resources": None}, headers=admin)
        assert resp.status_code == code and "internal" not in resp.text
        assert settings.execution().model_dump() == active
    assert client.put(url, json={**active, "archive_id": None}, headers=admin).status_code == 200
    assert settings.execution().run_fields() == {"type": "run_sized", "resources": DEFAULT_RESOURCES}
    assert client.post(remove, headers=admin, json={"reference": key}).status_code == 200


def test_runc_administrator_can_manage_offline_archives_without_controller(web, tmp_path, monkeypatch):
    client, _ = web
    admin, user = login(client, "admin"), login(client, "alice")
    monkeypatch.setenv("TASI_DOCKER_RUNTIME", "docker")
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    controller = Mock(side_effect=AssertionError("Archive management must not call the execution controller"))
    monkeypatch.setattr(wire, "admin", controller)
    monkeypatch.setattr(wire, "prepare_image", controller)
    data = _archive().getvalue()
    url = "/sandbox/vm/images"
    upload = url + "/upload?filename=offline.tar"
    assert client.get(url, headers=user).status_code == 403
    assert client.post(upload, content=data, headers=user).status_code == 403
    response = client.post(upload, content=data, headers={**admin, "Content-Type": "application/octet-stream"})
    assert response.status_code == 200, response.text
    image = response.json()["image"]
    assert client.get(url, headers=admin).json()["images"] == [image]
    exported = client.get(f"{url}/{image['id']}/export", headers=admin)
    assert exported.status_code == 200 and exported.content == data
    assert settings.execution().archive_id is None
    assert client.post(url + "/delete", headers=admin, json={"reference": image["id"]}).status_code == 200
    assert client.get(url, headers=admin).json()["images"] == []
    controller.assert_not_called()


def test_controller_receives_only_content_addressed_images(tmp_path, monkeypatch):
    monkeypatch.setattr(docker_images, "STATE", tmp_path)
    backend = SimpleNamespace(image="sha256:" + "2" * 64, deployment="4" * 16)
    data = _archive().getvalue()
    key = hashlib.sha256(data).hexdigest()
    handler = docker_images.ImageHandler(backend)
    install = Mock()
    monkeypatch.setattr(docker_images, "_install", install)

    async def upload(ref, payload):
        reader = asyncio.StreamReader()
        reader.feed_data(payload)
        reader.feed_eof()
        out = []
        async def send(writer, row):
            out.append(row)
        monkeypatch.setattr(docker_images, "send", send)
        await handler({"type": "prepare_image", "archive_id": ref, "size": len(payload)}, reader, None)
        return out[-1]

    for ref in ["other:tag", "../path", "b" * 64]:
        assert asyncio.run(upload(ref, data))["type"] == "error"
    install.assert_not_called()
    assert asyncio.run(upload(key, data)) == {"type": "ready", "archive_id": key}
    install.assert_called_once()


@pytest.mark.parametrize("sandbox_mode", ["kata", "docker"])
def test_controller_mapping_is_bound_to_deployment_runtime_and_archive(tmp_path, monkeypatch, sandbox_mode):
    monkeypatch.setattr(docker_images, "STATE", tmp_path)
    backend = SimpleNamespace(image="sha256:" + "2" * 64, deployment="4" * 16, sandbox_mode=sandbox_mode)
    ref, image = "7" * 64, "sha256:" + "5" * 64
    record = dict(worker=backend.image, deployment=backend.deployment, archive=ref, image=image, sandbox_mode=sandbox_mode)
    target = tmp_path / (ref + ".json")
    target.write_text(json.dumps(record))
    assert docker_images.resolve_image(backend, ref) == image
    for k in record:
        target.write_text(json.dumps({**record, k: "another"}))
        with pytest.raises(ValueError):
            docker_images.resolve_image(backend, ref)
    target.write_text(json.dumps({key: value for key, value in record.items() if key != "sandbox_mode"}))
    if sandbox_mode == "kata":
        assert docker_images.resolve_image(backend, ref) == image
    else:
        with pytest.raises(ValueError):
            docker_images.resolve_image(backend, ref)


@pytest.mark.parametrize("mode,runtime_args", [("kata", KATA_ARGS), ("docker", DOCKER_ARGS)])
def test_image_admission_probes_in_selected_runtime(tmp_path, monkeypatch, mode, runtime_args):
    monkeypatch.setattr(docker_images, "STATE", tmp_path)
    backend = DockerBackend.__new__(DockerBackend)
    backend.image = "sha256:" + "2" * 64
    backend.deployment = "4" * 16
    backend.isolation_ready = True
    backend.sandbox_mode = mode
    backend.runtime_args = runtime_args
    image = "sha256:" + "5" * 64
    monkeypatch.setattr(docker_images, "_inspect", lambda *args: {"Id": args[-1], "Architecture": "amd64"}
                        if not args[-1].startswith("tasi-sandbox-worker-") else {"Id": image})
    monkeypatch.setattr(docker_images, "_verified", lambda *args: True)
    command = Mock()
    monkeypatch.setattr(docker_images, "_command", command)
    archive = _archive()
    key = hashlib.sha256(archive.getvalue()).hexdigest()
    docker_images._install(backend, key, archive)
    probe, = [call.args for call in command.call_args_list if call.args[0] == "run"]
    assert set(runtime_args) <= set(probe)
    assert {"--user=65534:65534", "--network=none", "--read-only", "--cap-drop=ALL"} <= set(probe)
    assert "--mount" not in probe
    assert ("--env=TASI_CONTAINER_RUNTIME=runc" in probe) == (mode == "docker")
    assert docker_images.resolve_image(backend, key) == image


@pytest.mark.parametrize("runtime_args", [KATA_ARGS, DOCKER_ARGS])
def test_snapshot_reads_owned_volume_in_selected_runtime(monkeypatch, runtime_args):
    worker = "sha256:" + "2" * 64
    backend = SimpleNamespace(image=worker, runtime_args=runtime_args,
                              volume_name=lambda _: "owned-data", volume_gib=lambda _: 10)
    command = Mock(return_value="null")
    monkeypatch.setattr(docker_images, "_command", command)
    machine = SimpleNamespace(data_gib=10, image="sha256:" + "5" * 64)
    assert docker_images._snapshot_pins(backend, machine, "session") is None
    args = command.call_args.args
    assert set(runtime_args) <= set(args)
    assert worker in args and machine.image not in args
    assert "type=volume,src=owned-data,dst=/sessions,readonly,volume-nocopy" in args
