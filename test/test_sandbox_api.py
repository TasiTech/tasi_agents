from contextlib import contextmanager
from io import BytesIO
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from src.agent.sandbox import docker_backend, sandbox_service
from src.agent.sandbox.models import SandboxSettings
from src.agent.vm import settings as vm_settings, wire
from src.common.data_base import SQLiteClient
from src.routers import sandbox as sandbox_router
from test.test_api_security import server, login  # Reuse the real session/CSRF boundary fixture.
from test.test_sandbox import sandbox

pytestmark = pytest.mark.usefixtures("development_tools")


@pytest.fixture
def managed_execution(monkeypatch, tmp_path):
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "false")
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_EXECUTION_BACKEND", "docker")
    database = SQLiteClient(str(tmp_path / "execution.db"))
    monkeypatch.setattr(vm_settings, "_store", lambda: database)
    monkeypatch.setattr(sandbox_router, "configured", lambda: True)
    monkeypatch.setattr(sandbox_service, "status", lambda: {
        "vm_execution": vm_settings.execution().model_dump(), "vm_settings": vm_settings.current().public(),
    })
    try:
        yield database
    finally:
        database.close()


def test_docker_execution_saves_against_controller_capabilities_and_rejects_stale_writes(
    server, managed_execution, monkeypatch,
):
    client, _, _, _ = server
    admin, alice = login(client, "admin"), login(client)
    archive = "a" * 64
    resources = {"vcpus": 2, "memory_mib": 2048, "data_gib": 4}
    inventory = {
        "runtimes": ["docker"], "resource_caps": {"vcpus": 4, "memory_mib": 4096, "data_gib": 8},
        "docker_capabilities": {"root": True, "network": True, "ssh": True, "gpu_count": 0},
    }
    controller = Mock(return_value=inventory)
    prepare = Mock()
    monkeypatch.setattr(wire, "admin", controller)
    monkeypatch.setattr(wire, "prepare_stored_image", prepare)
    route = "/sandbox/vm/execution"
    policy = {"user": "root", "network": True, "ssh": True, "gpu_count": 0}
    request = {"runtime": "docker", "resources": resources, "docker": policy,
               "archive_id": archive, "revision": "0" * 32}

    assert client.put(route, headers=alice, json=request).status_code == 403
    controller.assert_not_called()
    created = client.put(route, headers=admin, json=request)
    assert created.status_code == 200, created.text
    saved = created.json()["vm_execution"]
    assert saved == {**request, "revision": vm_settings.execution().revision}
    assert saved["revision"] != request["revision"]
    prepare.assert_called_once_with(archive)
    assert client.put(route, headers=admin, json=request).status_code == 409
    prepare.assert_called_once_with(archive)

    resource_patch = {"runtime": "docker", "resources": {**resources, "vcpus": 3}, "revision": saved["revision"]}
    update = client.put(route, headers=admin, json=resource_patch)
    assert update.status_code == 200, update.text
    current = update.json()["vm_execution"]
    assert current["resources"]["vcpus"] == 3
    assert current["docker"] == saved["docker"] and current["archive_id"] == archive

    prepare.reset_mock()
    candidate = {**request, "revision": current["revision"]}
    for patch, capabilities, expected, detail in (
        ({"runtime": "native"}, inventory, 503, "not supported"),
        ({}, {**inventory, "docker_capabilities": None}, 503, "policy"),
        ({}, {**inventory, "docker_capabilities": {"root": False}}, 422, "non-root"),
        ({}, {**inventory, "resource_caps": {}}, 503, "resource settings"),
        ({"resources": {**resources, "vcpus": 5}}, inventory, 422, "exceed node limits"),
    ):
        controller.return_value = capabilities
        error = client.put(route, headers=admin, json={**candidate, **patch})
        assert error.status_code == expected, error.text
        if expected == 503:
            assert error.json()["detail"] == "Internal server error"
        else:
            assert detail in error.json()["detail"]
        assert vm_settings.execution().model_dump() == current
    prepare.assert_not_called()
    controller.return_value = inventory
    for failure, code in ((ValueError("invalid archive"), 422), (OSError("private controller path"), 503)):
        prepare.side_effect = failure
        error = client.put(route, headers=admin, json=candidate)
        assert error.status_code == code
        assert str(failure) not in error.text
        assert vm_settings.execution().model_dump() == current
    monkeypatch.setattr(sandbox_router, "configured", lambda: False)
    assert client.put(route, headers=admin, json=candidate).status_code == 503


def test_vm_node_configuration_probe_and_reset_are_revision_checked(server, managed_execution, monkeypatch):
    monkeypatch.delenv("TASI_EXECUTION_BACKEND")
    client, _, _, _ = server
    headers = login(client, "admin")
    route = "/sandbox/vm/settings"
    revision = vm_settings.current().revision
    body = {"host": "node.example.test", "port": 9743, "users": ["alice"], "revision": revision}

    assert client.put(route, headers=headers, json={**body, "host": ""}).status_code == 400
    response = client.put(route, headers=headers, json=body)
    assert response.status_code == 200, response.text
    settings = response.json()["vm_settings"]
    assert settings["source"] == "admin" and settings["host"] == body["host"] and settings["users"] == ["alice"]
    assert client.put(route, headers=headers, json=body).status_code == 409

    probe = Mock()
    monkeypatch.setattr(wire, "probe", probe)
    test_route = "/sandbox/vm/test"
    current = {**body, "revision": settings["revision"]}
    assert client.post(test_route, headers=headers, json={**current, "host": ""}).status_code == 400
    assert client.post(test_route, headers=headers, json=body).status_code == 409
    assert client.post(test_route, headers=headers, json=current).status_code == 503
    probe.assert_not_called()
    monkeypatch.setattr(vm_settings, "tls_state", lambda: {"cert": True, "ca": True, "key": True})
    assert client.post(test_route, headers=headers, json=current).json() == {"connected": True}
    probe.assert_called_once_with(body["host"], body["port"])
    probe.side_effect = OSError("private node details")
    failed = client.post(test_route, headers=headers, json=current)
    assert failed.status_code == 503 and "private node details" not in failed.text
    reset = client.delete(route, headers=headers, params={"revision": current["revision"]})
    assert reset.status_code == 200
    assert reset.json()["vm_settings"]["source"] == "deployment"
    assert reset.json()["vm_settings"]["users"] == []


def test_vm_container_stop_cancel_and_snapshot_report_success_or_controller_conflict(
    server, managed_execution, monkeypatch,
):
    client, _, _, _ = server
    headers = login(client, "admin")
    controller = Mock(return_value=True)
    monkeypatch.setattr(wire, "admin", controller)
    user = {"user_id": "alice"}
    cancel = {**user, "run_id": "direct-run"}
    assert client.post("/sandbox/vms/stop", headers=headers, json=user).json() == {"stopped": True}
    controller.assert_called_with("stop", **user)
    assert client.post("/sandbox/vms/cancel", headers=headers, json=cancel).json() == {"cancelled": True}
    controller.assert_called_with("cancel", **cancel)
    controller.return_value = False
    assert client.post("/sandbox/vms/stop", headers=headers, json=user).status_code == 409
    assert client.post("/sandbox/vms/cancel", headers=headers, json=cancel).status_code == 409
    controller.side_effect = OSError("private socket")
    response = client.get("/sandbox/vms", headers=headers)
    assert response.status_code == 503 and "private socket" not in response.text

    def snapshot(owner, generation, reference, stream, limit):
        assert (owner, generation, reference) == ("alice", 2, "review")
        stream.write(b"image snapshot")
        stream.seek(0)

    store = Mock()
    store.upload.side_effect = lambda stream, name, source: {"name": name, "source": source, "size": len(stream.read())}
    monkeypatch.setattr(sandbox_service, "vm_image_store", lambda: store)
    monkeypatch.setattr(wire, "snapshot_image", snapshot)
    body = {**user, "generation": 2, "reference": "review"}
    route = "/sandbox/vms/save-image"
    result = client.post(route, headers=headers, json=body)
    assert result.status_code == 200, result.text
    assert result.json()["image"] == {"name": "review.tar.gz", "source": "snapshot", "size": 14}
    store.upload.reset_mock()
    for reason, code in (("conflict", 409), ("not_found", 404), ("size", 413), ("unavailable", 503)):
        monkeypatch.setattr(wire, "snapshot_image", Mock(side_effect=wire.SnapshotError(reason)))
        assert client.post(route, headers=headers, json=body).status_code == code
    store.upload.assert_not_called()


def test_sandbox_management_requires_admin_before_backend_access(server, monkeypatch):
    client, _, _, _ = server
    monkeypatch.setattr(sandbox_service, "status", lambda: (_ for _ in ()).throw(AssertionError("unauthorized backend call")))
    assert client.get("/sandbox/status").status_code == 401
    headers = login(client, "alice")
    assert client.get("/sandbox/status?user_id=admin", headers=headers).status_code == 403
    for path in ("/sandbox/images", "/sandbox/images/sha256:example/export", "/sandbox/instances"):
        assert client.get(path, headers=headers).status_code == 403
    for path in ("/sandbox/images/upload", "/sandbox/images/delete", "/sandbox/instances",
                 "/sandbox/instances/instance/save-image", "/sandbox/probe"):
        assert client.post(path, headers=headers, json={"reference": "demo:v1"}).status_code == 403


def test_local_sandbox_admin_manages_only_registered_owners_and_reports_backend_errors(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    container = {"id": "fixture-instance", "user_id": "alice"}
    listing = Mock(return_value=[container])
    create = Mock(return_value=container)
    change = Mock(return_value={**container, "status": "running"})
    remove = Mock()
    probe = Mock(return_value={"output": "sandbox-ok"})
    for name, implementation in (
        ("instances", listing), ("create_instance", create), ("instance_action", change),
        ("delete_image", remove), ("run", probe),
    ):
        monkeypatch.setattr(sandbox_service, name, implementation)
    assert client.get("/sandbox/instances", headers=headers).json() == {"instances": [container]}
    assert client.post("/sandbox/instances", headers=headers, json={"user_id": "missing"}).status_code == 404
    create.assert_not_called()
    assert client.post("/sandbox/instances", headers=headers, json={"user_id": "alice"}).json() == {"instance": container}
    create.assert_called_once_with("alice")
    assert client.post("/sandbox/instances/fixture-instance/start", headers=headers).json() == {"instance": change.return_value}
    change.assert_called_once_with("fixture-instance", "start")
    assert client.post("/sandbox/probe", headers=headers).json() == probe.return_value
    probe.assert_called_once_with("admin", ["/bin/sh", "-c", "printf sandbox-ok"], None, 10)
    assert client.post("/sandbox/images/delete", headers=headers, json={"reference": "demo:v1"}).json() == {"deleted": "demo:v1"}
    remove.assert_called_once_with("demo:v1")
    listing.side_effect = OSError("private daemon socket")
    response = client.get("/sandbox/instances", headers=headers)
    assert response.status_code == 503 and "private daemon socket" not in response.text


def test_execution_mode_gate_blocks_wrong_management_paths_and_checks_active_image(server, managed_execution, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    archive = "a" * 64
    node = {"host": "node.example.test", "port": 9743, "users": [], "revision": "0" * 64}
    assert client.put("/sandbox/vm/settings", headers=headers, json=node).status_code == 409
    assert client.get("/sandbox/instances", headers=headers).status_code == 409
    execution = vm_settings.execution()
    execution.archive_id = archive
    monkeypatch.setattr(vm_settings, "execution", lambda: execution)
    store = Mock()
    monkeypatch.setattr(sandbox_service, "vm_image_store", store)
    deletion = client.post("/sandbox/vm/images/delete", headers=headers, json={"reference": archive})
    assert deletion.status_code == 409 and "active archive" in deletion.json()["detail"]
    store.assert_not_called()
    monkeypatch.setattr(wire, "admin", Mock(side_effect=RuntimeError("controller unavailable")))
    assert client.get("/sandbox/vms", headers=headers).status_code == 503
    monkeypatch.setattr(wire, "snapshot_image", Mock(side_effect=OSError("snapshot storage unavailable")))
    snapshot = {"user_id": "alice", "generation": 1, "reference": "demo"}
    assert client.post("/sandbox/vms/save-image", headers=headers, json=snapshot).status_code == 503
    monkeypatch.delenv("TASI_EXECUTION_BACKEND")
    assert client.post("/sandbox/vms/save-image", headers=headers, json=snapshot).status_code == 409
    for incompatible in ({"archive_id": archive}, {"docker": {"user": "agent", "network": False, "gpu_count": 0}}):
        response = client.put("/sandbox/vm/execution", headers=headers,
                              json={"runtime": "docker", "resources": None, "revision": execution.revision, **incompatible})
        assert response.status_code == 422 and "Docker controller" in response.json()["detail"]


def test_vm_node_settings_can_be_preconfigured_and_storage_errors_are_controlled(server, managed_execution, monkeypatch):
    client, _, _, _ = server
    admin = login(client, "admin")
    monkeypatch.delenv("TASI_EXECUTION_BACKEND")
    monkeypatch.setattr(sandbox_router, "configured", lambda: False)
    controller = Mock()
    monkeypatch.setattr(wire, "admin", controller)
    endpoint = "/sandbox/vm/execution"
    policy = {"runtime": "native", "resources": None, "revision": vm_settings.execution().revision}
    saved = client.put(endpoint, headers=admin, json=policy)
    assert saved.status_code == 200 and saved.json()["vm_execution"]["runtime"] == "native"
    controller.assert_not_called()
    next_policy = {**policy, "revision": saved.json()["vm_execution"]["revision"]}
    monkeypatch.setattr(sandbox_router, "configured", lambda: True)
    controller.return_value = {"runtimes": ["native"]}
    saved = client.put(endpoint, headers=admin, json=next_policy)
    assert saved.status_code == 200 and saved.json()["vm_execution"]["resources"] is None
    controller.assert_called_once_with("instances")
    next_policy["revision"] = saved.json()["vm_execution"]["revision"]
    monkeypatch.setattr(vm_settings, "update_execution", Mock(side_effect=vm_settings.SettingsUnavailable("fixture db")))
    assert client.put(endpoint, headers=admin, json=next_policy).status_code == 503
    monkeypatch.setattr(vm_settings, "update", Mock(side_effect=ValueError("Invalid account configuration")))
    node = {"host": "node.example.test", "port": 9743, "users": ["alice"], "revision": vm_settings.current().revision}
    response = client.put("/sandbox/vm/settings", headers=admin, json=node)
    assert response.status_code == 400 and response.json()["detail"] == "Invalid account configuration"


def test_internal_sandbox_administrator_rejects_missing_and_nonadmin_actor(monkeypatch):
    for actor, status in ((None, 401), ({"user_id": "alice", "role": "user"}, 403)):
        monkeypatch.setattr(sandbox_router, "current_user", lambda: actor)
        with pytest.raises(HTTPException) as denied:
            sandbox_router.administrator()
        assert denied.value.status_code == status


def test_chunked_archive_upload_cannot_exceed_limit_without_content_length(server, monkeypatch):
    client, _, _, _ = server
    headers = {**login(client, "admin"), "Content-Type": "application/octet-stream"}
    monkeypatch.setenv("TASI_SANDBOX_MAX_IMAGE_BYTES", "4")
    store = Mock()
    monkeypatch.setattr(sandbox_service, "load_image", store)
    response = client.post("/sandbox/images/upload?filename=example.tar", headers=headers,
                           content=iter([b"abc", b"def"]))
    assert response.status_code == 413
    store.assert_not_called()


def test_retired_registration_and_unmanaged_images_never_reach_docker(server, sandbox, monkeypatch):
    client, _, _, _ = server
    _, records = sandbox
    image_id = "sha256:" + "c" * 64
    records["system:sandbox:images"] = [image_id]  # Old records mixed manual registrations and uploads.
    backend = Mock(side_effect=AssertionError("The local catalog must be checked before contacting Docker"))
    monkeypatch.setattr(docker_backend, "client", backend)
    headers = login(client, "admin")
    assert client.post("/sandbox/images/register", headers=headers, json={"reference": image_id}).status_code == 404
    assert client.get("/sandbox/images", headers=headers).json() == {"images": []}
    assert client.get(f"/sandbox/images/{image_id}/export", headers=headers).status_code == 400
    assert client.post("/sandbox/images/delete", headers=headers, json={"reference": image_id}).status_code == 400
    for reference in (image_id, "unrelated-host-image:latest"):
        result = client.put("/sandbox/settings", headers=headers, json={"settings": {"mode": "docker", "image": reference}})
        assert result.status_code == 400
    backend.assert_not_called()


def test_admin_saves_instance_and_downloads_complete_image_then_closes_stream(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    image_id = "sha256:" + "d" * 64
    save = Mock(return_value={"id": image_id, "source": "snapshot"})
    monkeypatch.setattr(sandbox_service, "save_instance_image", save)
    response = client.post("/sandbox/instances/instance/save-image", headers=headers,
                           json={"reference": "demo:v1", "workspace_id": "a" * 24})
    assert response.status_code == 200
    assert response.json()["image"] == save.return_value
    save.assert_called_once_with("instance", "demo:v1", "a" * 24)

    data = b"chunk" * 250000
    stream = BytesIO(data)

    @contextmanager
    def export(reference):
        assert reference == image_id
        with stream:
            yield "demo-v1.tar", stream

    monkeypatch.setattr(sandbox_service, "export_image", export)
    response = client.get(f"/sandbox/images/{image_id}/export", headers=headers)
    assert response.status_code == 200 and response.content == data
    assert response.headers["content-disposition"] == 'attachment; filename="demo-v1.tar"'
    assert response.headers["content-length"] == str(len(data))
    assert response.headers["content-type"] == "application/x-tar"
    assert response.headers["cache-control"] == "no-store"
    assert stream.closed


def test_sandbox_settings_are_typed_and_admin_only(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    monkeypatch.setattr(sandbox_service, "save_settings", lambda settings: settings.model_dump())
    response = client.put("/sandbox/settings", headers=headers, json={"settings": SandboxSettings(mode="docker").model_dump()})
    assert response.status_code == 200
    assert response.json()["settings"]["mode"] == "docker"
    for settings in ({"mode": "docker", "privileged": True}, {"mode": "native", "memory_mb": 0}):
        assert client.put("/sandbox/settings", headers=headers, json={"settings": settings}).status_code == 422


def test_saving_docker_returns_an_actionable_error_without_a_socket(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")

    def unavailable():
        raise RuntimeError("private connection details")

    monkeypatch.setattr(docker_backend, "client", unavailable)
    response = client.put("/sandbox/settings", headers=headers, json={"settings": {"mode": "docker"}})
    assert response.status_code == 400
    assert "--docker-sandbox" in response.json()["detail"]
    assert "private connection details" not in response.text


def test_docker_control_plane_requires_sandbox_execution(server, monkeypatch):
    client, _, _, _ = server
    headers = login(client, "admin")
    monkeypatch.setenv("TASI_SANDBOX_REQUIRE_ISOLATION", "true")
    assert sandbox_service.settings().mode == "docker"
    response = client.put("/sandbox/settings", headers=headers, json={"settings": {"mode": "disabled"}})
    assert response.status_code == 400


def test_generated_artifacts_and_downloads_enforce_ownership(server, monkeypatch, tmp_path):
    from src.common.config import g_config
    from src.agent.sandbox.context import SandboxContext
    from src.agent.sandbox.files import WorkspaceFiles
    client, _, _, _ = server
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    root = sandbox_service.workspace("alice")
    (root / "report.txt").write_text("private report")
    files = WorkspaceFiles(sandbox_service.execution_queue())
    artifact = files.collect(SandboxContext("alice", "chat-1"), root, {}, "job", 1024)[0]
    headers = login(client, "alice")
    result = client.get("/file/sandbox_artifacts?session_id=chat-1", headers=headers)
    assert result.status_code == 200 and result.json()["artifacts"][0]["id"] == artifact["id"]
    assert client.get(artifact["download_url"], headers=headers).content == b"private report"
    assert client.get("/file/sandbox_artifacts?user_id=bob&session_id=chat-1", headers=headers).status_code == 403
    headers = login(client, "bob")
    assert client.get(artifact["download_url"], headers=headers).status_code == 403


def test_audio_and_video_can_stream_inline_from_the_owners_workspace(server, monkeypatch, tmp_path):
    from src.agent.sandbox.context import SandboxContext
    from src.agent.sandbox.files import WorkspaceFiles
    from src.common.config import g_config

    client, _, _, _ = server
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    sandbox_service.workspace("alice")
    source = tmp_path / "media-output"
    source.mkdir()
    media_types = {"recording.wav": "audio/wav", "recording.m4a": "audio/mp4", "video.webm": "video/webm"}
    for name in media_types:
        (source / name).write_bytes(b"media-preview")
    artifacts = WorkspaceFiles(sandbox_service.execution_queue()).collect(
        SandboxContext("alice", "media-session"), source, {}, "media-run", 1024,
    )
    assert {artifact["filename"] for artifact in artifacts} == set(media_types)
    headers = login(client, "alice")
    for artifact in artifacts:
        response = client.get(artifact["render_url"], headers={**headers, "Range": "bytes=0-4"})
        assert response.status_code == 206
        assert response.headers["content-type"] == media_types[artifact["filename"]]
        assert response.headers["content-disposition"].startswith("inline")
        assert response.content == b"media"
    other_user = login(client, "bob")
    for artifact in artifacts:
        assert client.get(artifact["render_url"], headers=other_user).status_code == 403


def test_generated_office_files_can_be_previewed_and_downloaded(server, monkeypatch, tmp_path):
    from docx import Document
    from openpyxl import Workbook
    from pptx import Presentation
    from src.agent.sandbox.context import SandboxContext
    from src.agent.sandbox.files import WorkspaceFiles
    from src.agent.vm import office_preview
    from src.common.config import g_config

    client, _, _, _ = server
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    sandbox_service.workspace("alice")
    source = tmp_path / "guest-output"
    source.mkdir()
    document = Document()
    document.add_paragraph("立项方案生成成功")
    document.save(source / "立项方案.docx")
    presentation = Presentation()
    presentation.slides.add_slide(presentation.slide_layouts[0]).shapes.title.text = "项目汇报生成成功"
    presentation.save(source / "项目汇报.pptx")
    workbook = Workbook()
    workbook.active.append(["预算", "金额"])
    workbook.active.append(["运行费用", 42])
    workbook.save(source / "预算与进度.xlsx")

    files = WorkspaceFiles(sandbox_service.execution_queue())
    artifacts = files.collect(SandboxContext("alice", "artifact-session"), source, {}, "office-run", 2_000_000)
    headers = login(client, "alice")
    listed = client.get("/file/sandbox_artifacts?session_id=artifact-session", headers=headers)
    assert {item["filename"] for item in listed.json()["artifacts"]} == {
        "立项方案.docx", "项目汇报.pptx", "预算与进度.xlsx",
    }
    assert client.get("/file/sandbox_artifacts?session_id=other", headers=headers).json()["artifacts"] == []
    def layout(user, suffix, content):
        assert user == "alice" and suffix in {".docx", ".xlsx", ".pptx"} and content.startswith(b"PK")
        if suffix == ".pptx":
            raise RuntimeError("Test fallback")
        return b"%PDF-1.4\n"

    monkeypatch.setattr(office_preview, "render_in_sandbox", layout)
    for artifact in artifacts:
        suffix = artifact["filename"].rsplit(".", 1)[-1]
        preview = client.get(artifact["render_url"], headers=headers)
        assert preview.status_code == 200 and preview.headers["content-type"].startswith("text/html")
        assert {"docx": "立项方案生成成功", "pptx": "项目汇报生成成功", "xlsx": "运行费用"}[suffix] in preview.text
        native_preview = client.get(artifact["render_url"] + "&layout=true", headers=headers)
        if suffix == "pptx":
            assert native_preview.status_code == 503
            assert native_preview.headers["content-type"].startswith("application/json")
            assert "项目汇报生成成功" not in native_preview.text
        else:
            assert native_preview.status_code == 200
            assert native_preview.headers["content-type"] == "application/pdf"
            assert native_preview.content.startswith(b"%PDF-")
        download = client.get(artifact["download_url"], headers=headers)
        assert download.headers["content-disposition"].startswith("attachment")
        assert download.content == (source / artifact["filename"]).read_bytes()
    other_user = login(client, "bob")
    assert client.get("/file/sandbox_artifacts?session_id=artifact-session", headers=other_user).json()["artifacts"] == []
    assert client.get(artifacts[0]["render_url"] + "&layout=true", headers=other_user).status_code == 403


def test_office_layout_uses_the_bundled_renderer_without_session_network(monkeypatch):
    from src.agent import vm
    from src.agent.vm import office_preview, settings

    selected = settings.ExecutionSettings(
        runtime="docker", resources={"vcpus": 2, "memory_mib": 4096, "data_gib": 10},
        archive_id="f" * 64, docker={"user": "root", "network": True, "gpu_count": 0}, revision="0" * 32,
    )
    monkeypatch.setattr(vm, "authorize", lambda _: None)
    monkeypatch.setattr(vm, "docker_execution", lambda: True)
    monkeypatch.setattr(settings, "execution", lambda: selected)
    sent = []

    def render(user, name, suffix, source, options):
        sent.append(options)
        return b"%PDF-1.4"

    monkeypatch.setattr(office_preview, "_request_preview", render)
    assert office_preview.render_in_sandbox("alice", ".pptx", b"original") == b"%PDF-1.4"
    assert sent == [{
        "type": "run_docker", "resources": selected.resources,
        "docker": {"user": "agent", "network": False, "gpu_count": 0},
    }]


def test_upload_streams_to_docker_and_rejects_empty_or_oversized_archive(server, monkeypatch):
    client, _, _, _ = server
    headers = {**login(client, "admin"), "Content-Type": "application/octet-stream"}
    captured = []
    monkeypatch.setattr(sandbox_service, "load_image", lambda stream: captured.append(stream.read()) or [{"id": "test"}])
    response = client.post("/sandbox/images/upload?filename=offline.tar", headers=headers, content=b"docker-save-bytes")
    assert response.status_code == 200 and captured == [b"docker-save-bytes"]
    assert client.post("/sandbox/images/upload?filename=image.exe", headers=headers, content=b"x").status_code == 400
    assert client.post("/sandbox/images/upload?filename=image.tar", headers=headers, content=b"").status_code == 400
    monkeypatch.setenv("TASI_SANDBOX_MAX_IMAGE_BYTES", "4")
    assert client.post("/sandbox/images/upload?filename=image.tar", headers=headers, content=b"too large").status_code == 413
