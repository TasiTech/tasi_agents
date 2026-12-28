from __future__ import annotations

import copy
import json
import os
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pypdf import PdfReader

from src.api import onlyoffice
from src.api.sys_api import file_api
from src.common.config import g_config
from src.routers import file as file_router
from src.api import security


@pytest.fixture(autouse=True)
def authenticated_file_user(monkeypatch):
    # These tests exercise file handling with a verified identity; the complete
    # session verification is covered separately in test_api_security.py.
    monkeypatch.setattr(security, "authenticate", lambda connection: {"user_id": "u1", "role": "user"})


def _build_client() -> TestClient:
    app = FastAPI()
    app.add_middleware(security.AuthenticationMiddleware)
    app.include_router(file_router.router, prefix="/file")
    return TestClient(app)


def test_file_missing_paths_report_context_without_exposing_other_locations(monkeypatch, tmp_path):
    from fastapi import HTTPException

    monkeypatch.setattr(file_api, "get_user_workspace_root", lambda *args, **kwargs: None)
    with pytest.raises(HTTPException) as no_workspace:
        file_api._resolve_workspace_file("u1", "report.md")
    assert no_workspace.value.status_code == 500
    with pytest.raises(HTTPException) as empty_path:
        file_api._resolve_workspace_file("u1", "")
    assert empty_path.value.status_code == 400
    with pytest.raises(HTTPException) as empty_doc:
        file_api._resolve_document_file("u1", "")
    assert empty_doc.value.status_code == 400

    root = tmp_path / "workspace"
    root.mkdir()
    (root / "archive").mkdir()
    (root / "report.md").write_text("report", encoding="utf-8")
    (tmp_path / "private.docx").write_bytes(b"fixture")
    assert "Available files in .: report.md" in file_api._describe_missing_workspace_file(root, "asdf.xyz")
    assert file_api._describe_missing_workspace_file(root, "archive/example.txt") == "file not found: archive/example.txt"
    assert file_api._describe_missing_workspace_file(root, "../example.txt") == "file not found: ../example.txt"

    record = {"doc_name": "file.txt", "doc_location": str(root / "missing.txt"), "doc_store_mode": "local"}
    monkeypatch.setattr(file_api.database_client, "hget", lambda *args: record)
    with pytest.raises(HTTPException) as missing_doc:
        file_api._resolve_document_file("u1", "missing")
    assert missing_doc.value.status_code == 404


def test_onlyoffice_disabled_and_invalid_source_inputs_have_explicit_errors(monkeypatch):
    from fastapi import HTTPException

    monkeypatch.setattr(onlyoffice.OnlyOffice, "from_env", lambda: None)
    with _build_client() as client:
        assert client.get("/file/onlyoffice/source?ticket=invalid").status_code == 404
    with pytest.raises(HTTPException) as rejected:
        onlyoffice.grant_key("invalid")
    assert rejected.value.status_code == 403
    with pytest.raises(ValueError, match="segment"):
        onlyoffice._decode_segment("invalid segment")
    with pytest.raises(ValueError, match="object"):
        onlyoffice._decode_segment("W10")  # JSON array


def test_office_preview_renders_embedded_images_and_reports_parser_failures(monkeypatch, tmp_path):
    from src.agent.vm import office_preview

    payload = b"PK\x03\x04 document fixture"
    metadata = {"doc_name": "slides.pptx", "doc_store_mode": "s3", "doc_location": "reports/slides.pptx"}
    monkeypatch.setattr(file_api.database_client, "hget", lambda *args: metadata)
    monkeypatch.setattr(file_api, "S3Conn", lambda: Mock(get=Mock(return_value=payload)))
    (tmp_path / "outside.png").write_bytes(b"outside")
    parsed = tmp_path / "parsed"
    parsed.mkdir()
    (parsed / "plot.png").write_bytes(b"plot")
    markdown = parsed / "render.md"
    markdown.write_text(
        "## Summary\n![Plot](plot.png)\n![Missing](missing.png)\n![Outside](../outside.png)\n"
        "![Remote](https://example.test/figure.png)\n![Embedded](data:image/png;base64,YWJj)",
        encoding="utf-8",
    )

    def parser(source, output):
        assert Path(source).read_bytes() == payload
        return Mock(parse=Mock(return_value=(str(markdown), str(parsed))))

    monkeypatch.setattr(file_api, "OfficeParser", parser)
    render = Mock(return_value=b"%PDF-1.4 fixture")
    monkeypatch.setattr(office_preview, "render_in_sandbox", render)
    with _build_client() as client:
        params = {"user_id": "u1", "doc_id": "slide"}
        html = client.get("/file/render", params=params)
        assert html.status_code == 200 and "data:image/png;base64,cGxvdA==" in html.text
        assert "missing.png" in html.text and "https://example.test/figure.png" in html.text
        assert "b3V0c2lkZQ==" not in html.text
        pdf = client.get("/file/render", params={**params, "layout": "true"})
        assert pdf.status_code == 200 and pdf.content == b"%PDF-1.4 fixture"
        render.assert_called_once_with("u1", ".pptx", payload)
        render.side_effect = RuntimeError("fixture sandbox unavailable")
        assert client.get("/file/render", params={**params, "layout": "true"}).status_code == 503
        monkeypatch.setattr(file_api, "OfficeParser", Mock(side_effect=OSError("fixture parser failure")))
        assert client.get("/file/render", params=params).status_code == 500
        metadata["doc_name"] = "binary.bin"
        assert client.get("/file/render", params=params).status_code == 400


def test_onlyoffice_file_body_validates_supported_type_size_and_read_errors(monkeypatch, tmp_path):
    from fastapi import HTTPException
    from src.api import onlyoffice

    body = b"PK\x03\x04xx"
    monkeypatch.setattr(onlyoffice, "MAX_FILE_SIZE", len(body))
    inline = file_api.ResolvedFile("report.docx", "application/octet-stream", content_bytes=body)
    assert file_api._onlyoffice_file_data(inline) == ("docx", body)
    for document, code in (
        (file_api.ResolvedFile("image.png", "image/png"), 415),
        (file_api.ResolvedFile("report.pptx", "application/octet-stream", local_path=tmp_path / "missing.pptx"), 404),
        (file_api.ResolvedFile("report.docx", "application/octet-stream", content_bytes=body + b"more"), 413),
        (file_api.ResolvedFile("report.xlsx", "application/octet-stream", content_bytes=b"invalid"), 413),
        (file_api.ResolvedFile("report.xlsx", "application/octet-stream", content_bytes=b"bad"), 415),
    ):
        with pytest.raises(HTTPException) as failure:
            file_api._onlyoffice_file_data(document)
        assert failure.value.status_code == code


def test_file_export_fallbacks_do_not_emit_unescaped_markup(monkeypatch):
    def unavailable(*_args, **_kwargs):
        raise RuntimeError("fixture unavailable")

    monkeypatch.setattr("markdown2.markdown", unavailable)
    assert file_api._markdown_to_html("<hello>") == "<pre>&lt;hello&gt;</pre>"
    monkeypatch.setattr(file_api, "_append_pdf_block", unavailable)
    document = file_api._build_message_pdf("Report", "Plain text", "<p>Ignored formatted body</p>")
    assert document.startswith(b"%PDF")
    assert PdfReader(BytesIO(document)).metadata.title == "Report"
    assert file_api._safe_export_filename(".. / ") == "Assistant Reply.pdf"


def test_file_list_deduplicates_and_sorts_previewable_files_in_the_callers_workspace(monkeypatch, tmp_path):
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path)})
    for offset, name in enumerate((
        "u1/travel/maps/route.html", "u1/docs/notes.md", "u1/manual.pdf",
        "u1/config/secret.json", "u1/.private/report.html", "u1/raw.bin", "other/other.pdf",
    )):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"fixture")
        os.utime(path, (1700000000 + offset, 1700000000 + offset))

    with _build_client() as client:
        response = client.get("/file/list", params={"user_id": "u1", "limit": 20})
        assert response.status_code == 200, response.text
        files = response.json()["files"]
        assert [item["relative_path"] for item in files] == ["manual.pdf", "docs/notes.md", "travel/maps/route.html"]
        assert all(item["size"] == len(b"fixture") for item in files)
        assert client.get("/file/list", params={"user_id": "u1", "limit": 0}).json()["files"] == files[:1]
        assert client.get("/file/list", params={"user_id": "other"}).status_code == 403
        assert client.get("/file/list", params={"user_id": "u1", "limit": "none"}).status_code == 422
        monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "new-workspace")})
        assert client.get("/file/list", params={"user_id": "u1"}).json()["files"] == []


def test_pdf_export_renders_formatted_content_and_rejects_an_empty_message(monkeypatch):
    # A known local font makes text extraction deterministic across build hosts.
    monkeypatch.setattr(file_api.pdfmetrics, "getRegisteredFontNames", lambda: [])
    monkeypatch.setattr(file_api, "UnicodeCIDFont", Mock(side_effect=ValueError("font unavailable")))
    markup = """<article>Plain text<h1>Overview</h1><h2>Details</h2><h3>Results</h3>
    <p>Completed review</p><blockquote>A quotation</blockquote><hr><br>
    <pre>sample code</pre><ul><li>Unordered item</li></ul><ol><li>Ordered item</li></ol>
    <table><tr><th>Metric name</th><th>Amount</th></tr><tr><td>Reports</td><td>12</td></tr></table>
    <aside>A closing note</aside><script>PRIVATE SCRIPT MARKER</script></article>"""

    with _build_client() as client:
        route = "/file/export_message_pdf"
        pdf = client.post(route, json={"title": "Review: April?", "html": markup})
        assert pdf.status_code == 200, pdf.text
        assert pdf.headers["content-type"] == "application/pdf"
        assert pdf.headers["content-disposition"].endswith("Review_%20April.pdf")
        pages = PdfReader(BytesIO(pdf.content)).pages
        text = "\n".join(page.extract_text() for page in pages)
        for marker in ("Overview", "Completed review", "A quotation", "sample code", "Unordered item",
                       "Ordered item", "Metric name", "Reports", "A closing note"):
            assert marker in text
        assert "PRIVATE SCRIPT MARKER" not in text

        markdown = client.post(route, json={"title": " ", "content": "## Summary\n\nMarkdown paragraph"})
        assert markdown.status_code == 200
        assert "Assistant%20Reply.pdf" in markdown.headers["content-disposition"]
        assert "Markdown paragraph" in PdfReader(BytesIO(markdown.content)).pages[0].extract_text()
        empty = client.post(route, json={"content": " ", "html": "\n"})
        assert empty.status_code == 400
        assert empty.json()["detail"]["result_message"] == "content is required"


def test_document_download_resolves_remote_bytes_and_handles_missing_or_unsupported_storage(monkeypatch):
    documents = {
        "cloud": {"doc_name": "result.txt", "doc_store_mode": "s3", "doc_location": "documents/result.txt"},
        "missing": {"doc_name": "missing.txt", "doc_store_mode": "s3", "doc_location": "documents/missing.txt"},
        "invalid": {"doc_name": "result.txt", "doc_store_mode": "s3", "doc_location": "no-key"},
        "unsupported": {"doc_name": "result.txt", "doc_store_mode": "unknown"},
    }
    get = Mock(side_effect=lambda bucket, key: b"remote document" if key == "result.txt" else None)
    monkeypatch.setattr(file_api, "S3Conn", lambda: Mock(get=get))
    monkeypatch.setattr(file_api.database_client, "hget", lambda collection, doc_id: documents.get(doc_id))

    with _build_client() as client:
        route = "/file/download"
        doc = client.get(route, params={"user_id": "u1", "doc_id": "cloud"})
        assert doc.status_code == 200 and doc.content == b"remote document"
        get.assert_called_once_with("documents", "result.txt")
        for doc_id, status in (("missing", 404), ("unknown", 404), ("invalid", 500), ("unsupported", 500)):
            assert client.get(route, params={"user_id": "u1", "doc_id": doc_id}).status_code == status
        assert get.call_count == 2
        assert client.get(route, params={"user_id": "u1"}).status_code == 400
        assert client.get(route, params={"user_id": "u1", "path": "test.txt", "doc_id": "cloud"}).status_code == 400


def test_render_workspace_html_file_inline(tmp_path) -> None:
    workspace_base = tmp_path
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


def test_download_workspace_file_blocks_escape(tmp_path) -> None:
    workspace_base = tmp_path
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


def test_download_document_by_doc_id_from_local_store(monkeypatch, tmp_path) -> None:
    workspace_base = tmp_path

    with _build_client() as client:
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


def test_render_docx_document_by_doc_id_as_html(monkeypatch, tmp_path) -> None:
    docx = pytest.importorskip("docx")
    workspace_base = tmp_path

    with _build_client() as client:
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


def test_download_workspace_file_accepts_workspace_alias(tmp_path) -> None:
    workspace_base = tmp_path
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


def test_download_workspace_file_missing_reports_close_match(tmp_path) -> None:
    workspace_base = tmp_path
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
