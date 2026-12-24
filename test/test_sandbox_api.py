from contextlib import contextmanager
from io import BytesIO
from unittest.mock import Mock

import pytest

from src.agent.sandbox import docker_backend, sandbox_service
from src.agent.sandbox.models import SandboxSettings
from test.test_api_security import server, login  # Reuse the real session/CSRF boundary fixture.
from test.test_sandbox import sandbox

pytestmark = pytest.mark.usefixtures("development_tools")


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
        assert native_preview.status_code == 200
        if suffix == "pptx":
            assert "项目汇报生成成功" in native_preview.text
        else:
            assert native_preview.headers["content-type"] == "application/pdf"
            assert native_preview.content.startswith(b"%PDF-")
        download = client.get(artifact["download_url"], headers=headers)
        assert download.headers["content-disposition"].startswith("attachment")
        assert download.content == (source / artifact["filename"]).read_bytes()
    other_user = login(client, "bob")
    assert client.get("/file/sandbox_artifacts?session_id=artifact-session", headers=other_user).json()["artifacts"] == []
    assert client.get(artifacts[0]["render_url"] + "&layout=true", headers=other_user).status_code == 403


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
