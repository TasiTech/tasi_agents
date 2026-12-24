from __future__ import annotations

import copy
import json
import os
import shutil
import uuid
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

os.environ.setdefault("RUNTIME_ROOT", str((Path.cwd() / ".tmp" / "test_file_api_runtime").resolve()))

from src.api.sys_api import file_api
from src.common.config import g_config
from src.routers import file as file_router
from src.api import security


@pytest.fixture(autouse=True)
def authenticated_file_user(monkeypatch):
    # These tests exercise file handling with a verified identity; the complete
    # session verification is covered separately in test_api_security.py.
    monkeypatch.setattr(security, "authenticate", lambda connection: {"user_id": "u1", "role": "user"})


def _make_tmp_dir(prefix: str) -> Path:
    target = (Path.cwd() / ".tmp" / f"{prefix}_{uuid.uuid4().hex[:8]}").resolve()
    target.mkdir(parents=True, exist_ok=True)
    return target


def _build_client() -> TestClient:
    app = FastAPI()
    app.add_middleware(security.AuthenticationMiddleware)
    app.include_router(file_router.router, prefix="/file")
    return TestClient(app)


def test_render_workspace_html_file_inline() -> None:
    workspace_base = _make_tmp_dir("file_api_render")
    original_global_config = copy.deepcopy(g_config)
    client = _build_client()

    try:
        g_config.clear()
        g_config.update({"workspace": {"base_path": str(workspace_base)}})

        target = workspace_base / "u1" / "travel" / "maps" / "trip_map.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("<html><body>trip map</body></html>", encoding="utf-8")

        response = client.get(
            "/file/render",
            params={"user_id": "u1", "path": "travel/maps/trip_map.html"},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert response.headers["content-disposition"].startswith("inline;")
        assert "trip map" in response.text
    finally:
        g_config.clear()
        g_config.update(original_global_config)
        shutil.rmtree(workspace_base, ignore_errors=True)


def test_render_mp4_supports_video_seeking(monkeypatch, tmp_path):
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    video = tmp_path / "u1" / "outputs" / "kling-result.mp4"
    video.parent.mkdir(parents=True)
    video.write_bytes(b"0000ftypmp42")
    with _build_client() as client:
        response = client.get("/file/render", params={"path": "outputs/kling-result.mp4"},
                              headers={"Range": "bytes=4-7"})
    assert response.status_code == 206
    assert response.headers["content-type"] == "video/mp4"
    assert response.headers["content-disposition"].startswith("inline;")
    assert response.content == b"ftyp"


def test_download_workspace_file_blocks_escape() -> None:
    workspace_base = _make_tmp_dir("file_api_escape")
    original_global_config = copy.deepcopy(g_config)
    client = _build_client()

    try:
        g_config.clear()
        g_config.update({"workspace": {"base_path": str(workspace_base)}})

        response = client.get(
            "/file/download",
            params={"user_id": "u1", "path": "../escape.txt"},
        )

        assert response.status_code == 403
        assert response.json()["detail"]["result_message"] == "path must stay within the user workspace"
    finally:
        g_config.clear()
        g_config.update(original_global_config)
        shutil.rmtree(workspace_base, ignore_errors=True)


def test_download_document_by_doc_id_from_local_store(monkeypatch) -> None:
    workspace_base = _make_tmp_dir("file_api_doc")
    client = _build_client()

    try:
        doc_path = workspace_base / "guide.pdf"
        doc_path.write_bytes(b"%PDF-1.4 demo")

        monkeypatch.setattr(
            file_api.database_client,
            "hget",
            lambda key, doc_id: json.dumps(
                {
                    "doc_name": "guide.pdf",
                    "doc_store_mode": "local",
                    "doc_location": str(doc_path),
                }
            ),
        )

        response = client.get(
            "/file/download",
            params={"user_id": "u1", "doc_id": "doc-1"},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("application/pdf")
        assert response.headers["content-disposition"].startswith("attachment;")
        assert response.content == b"%PDF-1.4 demo"
    finally:
        shutil.rmtree(workspace_base, ignore_errors=True)


def test_render_docx_document_by_doc_id_as_html(monkeypatch) -> None:
    docx = pytest.importorskip("docx")
    workspace_base = _make_tmp_dir("file_api_docx")
    client = _build_client()

    try:
        doc_path = workspace_base / "guide.docx"
        document = docx.Document()
        document.add_heading("Office Preview", level=1)
        document.add_paragraph("Docx content is renderable.")
        document.save(doc_path)

        monkeypatch.setattr(
            file_api.database_client,
            "hget",
            lambda key, doc_id: json.dumps(
                {
                    "doc_name": "guide.docx",
                    "doc_store_mode": "local",
                    "doc_location": str(doc_path),
                }
            ),
        )

        response = client.get(
            "/file/render",
            params={"user_id": "u1", "doc_id": "doc-1"},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert response.headers["content-disposition"].startswith("inline;")
        assert "Office Preview" in response.text
        assert "Docx content is renderable." in response.text
    finally:
        shutil.rmtree(workspace_base, ignore_errors=True)


def test_download_workspace_file_accepts_workspace_alias() -> None:
    workspace_base = _make_tmp_dir("file_api_workspace_alias")
    original_global_config = copy.deepcopy(g_config)
    client = _build_client()

    try:
        g_config.clear()
        g_config.update({"workspace": {"base_path": str(workspace_base)}})

        target = workspace_base / "u1" / "reports" / "result.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("<html><body>workspace alias</body></html>", encoding="utf-8")

        response = client.get(
            "/file/download",
            params={"user_id": "u1", "path": "workspace/reports/result.html"},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert response.content.decode("utf-8") == "<html><body>workspace alias</body></html>"
    finally:
        g_config.clear()
        g_config.update(original_global_config)
        shutil.rmtree(workspace_base, ignore_errors=True)


def test_download_workspace_file_missing_reports_close_match() -> None:
    workspace_base = _make_tmp_dir("file_api_missing_hint")
    original_global_config = copy.deepcopy(g_config)
    client = _build_client()

    try:
        g_config.clear()
        g_config.update({"workspace": {"base_path": str(workspace_base)}})

        target = workspace_base / "u1" / "travel" / "maps" / "xian_trip_2026.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("<html><body>xian</body></html>", encoding="utf-8")

        response = client.get(
            "/file/download",
            params={"user_id": "u1", "path": "travel/maps/xian_2026_05_travel_route.html"},
        )

        assert response.status_code == 404
        assert "Did you mean: xian_trip_2026.html" in response.json()["detail"]["result_message"]
    finally:
        g_config.clear()
        g_config.update(original_global_config)
        shutil.rmtree(workspace_base, ignore_errors=True)
