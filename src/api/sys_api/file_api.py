from __future__ import annotations

import difflib
import base64
import hashlib
import html
import json
import mimetypes
import re
import tempfile
import time
from io import BytesIO
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Optional
from urllib.parse import quote

from fastapi import HTTPException, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

from src.agent.tools.workspace_paths import get_user_workspace_root
from src.api import onlyoffice
from src.api.base_api import BaseResponse, raise_http_exception
from src.api.security import bind_user_id
from src.common import DocumentOperResultCode, S3Conn, database_client, logger
from src.common.file_artifacts import candidate_workspace_relative_paths
from src.doc_processor.parser.office_parser import OfficeParser


@dataclass
class ResolvedFile:
    filename: str
    media_type: str
    local_path: Optional[Path] = None
    content_bytes: Optional[bytes] = None


class WorkspaceFilesResponse(BaseResponse):
    files: list[dict[str, Any]] = []


class ExportMessagePdfRequest(BaseModel):
    title: str = "Assistant Reply"
    content: str = ""
    html: Optional[str] = None


class OfficePreviewRequest(BaseModel):
    path: str = ""
    doc_id: str = ""
    language: Literal["en", "zh-CN"] = "zh-CN"


def _require_user_id(user_id: Optional[str]) -> str:
    normalized_user_id = str(user_id or "").strip()
    if not normalized_user_id:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            "user_id is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return normalized_user_id


_PLAYABLE_MEDIA = {
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".oga": "audio/ogg",
    ".m4a": "audio/mp4",
    ".flac": "audio/flac",
    ".mp4": "video/mp4",
    ".webm": "video/webm",
    ".mov": "video/quicktime",
}


def _guess_media_type(path_like: str, fallback: str = "application/octet-stream") -> str:
    playable = _PLAYABLE_MEDIA.get(Path(path_like).suffix.lower())
    if playable:
        return playable
    media_type, _ = mimetypes.guess_type(path_like)
    return media_type or fallback


def _describe_missing_workspace_file(workspace_root: Path, requested_path: str) -> str:
    normalized_requested = str(requested_path or "").strip().replace("\\", "/").lstrip("/")
    requested_parent = Path(normalized_requested).parent
    requested_name = Path(normalized_requested).name
    candidate_dir = (workspace_root / requested_parent).resolve()
    try:
        candidate_dir.relative_to(workspace_root.resolve())
    except ValueError:
        return f"file not found: {requested_path}"

    sibling_names: list[str] = []
    if candidate_dir.exists() and candidate_dir.is_dir():
        for entry in sorted(candidate_dir.iterdir()):
            if entry.is_file():
                sibling_names.append(entry.name)

    if requested_name and sibling_names:
        close_matches = difflib.get_close_matches(requested_name, sibling_names, n=3, cutoff=0.35)
        if close_matches:
            return f"file not found: {requested_path}. Did you mean: {', '.join(close_matches)}"
        return f"file not found: {requested_path}. Available files in {requested_parent.as_posix() or '.'}: {', '.join(sibling_names[:8])}"

    return f"file not found: {requested_path}"


def _is_sensitive_workspace_path(relative: Path) -> bool:
    return (relative.parts[0] in {"agents", "mcps", "tools", "config"}
            or any(part.startswith(".") for part in relative.parts)
            or relative.as_posix() in {"config.yaml", "config.yml", "users.json"}
            or relative.suffix.lower() in {".db", ".sqlite", ".sqlite3", ".pem", ".key"})


def _resolve_workspace_file(user_id: str, path: str) -> ResolvedFile:
    normalized_path = (path or "").strip()
    if not normalized_path:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            "path is required when doc_id is not provided",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    workspace_root = get_user_workspace_root(user_id, create=False)
    if workspace_root is None:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_GET_INFO_FAILED,
            "workspace.base_path is not configured",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    workspace_root_resolved = workspace_root.resolve()

    for candidate_path in candidate_workspace_relative_paths(normalized_path):
        target_path = (workspace_root_resolved / candidate_path).resolve()
        try:
            relative = target_path.relative_to(workspace_root_resolved)
        except ValueError:
            raise_http_exception(
                DocumentOperResultCode.DOCUMENT_RESULT_CODE_PERMISSION_DENIED,
                "path must stay within the user workspace",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        if relative.parts and _is_sensitive_workspace_path(relative):
            raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_PERMISSION_DENIED,
                                 "Configuration files are not downloadable", status_code=status.HTTP_403_FORBIDDEN)
        if target_path.exists() and target_path.is_file():
            return ResolvedFile(
                filename=target_path.name,
                media_type=_guess_media_type(target_path.name),
                local_path=target_path,
            )

    raise_http_exception(
        DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
        _describe_missing_workspace_file(workspace_root_resolved, normalized_path),
        status_code=status.HTTP_404_NOT_FOUND,
    )


def _resolve_document_file(user_id: str, doc_id: str) -> ResolvedFile:
    normalized_doc_id = (doc_id or "").strip()
    if not normalized_doc_id:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            "doc_id is required when path is not provided",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    raw_doc_info = database_client.hget(f"documents_{user_id}", normalized_doc_id)
    if not raw_doc_info:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
            f"document not found: {normalized_doc_id}",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(raw_doc_info, str):
        doc_info = json.loads(raw_doc_info)
    else:
        doc_info = raw_doc_info

    filename = str(doc_info.get("doc_name") or normalized_doc_id)
    media_type = _guess_media_type(filename)
    store_mode = str(doc_info.get("doc_store_mode") or "local").strip().lower()
    location = str(doc_info.get("doc_location") or "").strip()

    if store_mode == "local":
        local_path = Path(location)
        if not local_path.exists() or not local_path.is_file():
            raise_http_exception(
                DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
                f"document file not found: {filename}",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return ResolvedFile(filename=filename, media_type=media_type, local_path=local_path)

    if store_mode == "s3":
        bucket, _, key = location.partition("/")
        if not bucket or not key:
            raise_http_exception(
                DocumentOperResultCode.DOCUMENT_RESULT_CODE_GET_INFO_FAILED,
                f"invalid s3 doc location: {location}",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        content_bytes = S3Conn().get(bucket, key)
        if content_bytes is None:
            raise_http_exception(
                DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
                f"document bytes not found: {filename}",
                status_code=status.HTTP_404_NOT_FOUND,
            )
        return ResolvedFile(filename=filename, media_type=media_type, content_bytes=content_bytes)

    raise_http_exception(
        DocumentOperResultCode.DOCUMENT_RESULT_CODE_GET_INFO_FAILED,
        f"unsupported doc_store_mode: {store_mode}",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _resolve_file(user_id: str, *, path: str = "", doc_id: str = "") -> ResolvedFile:
    if bool(path.strip()) == bool(doc_id.strip()):
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            "exactly one of path or doc_id must be provided",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    if path.strip():
        return _resolve_workspace_file(user_id, path)
    return _resolve_document_file(user_id, doc_id)


def _build_content_disposition(filename: str, disposition_type: str) -> str:
    return f"{disposition_type}; filename*=UTF-8''{quote(filename)}"


def _build_file_response(resolved: ResolvedFile, *, inline: bool) -> Response:
    disposition_type = "inline" if inline else "attachment"
    headers = {"Content-Disposition": _build_content_disposition(resolved.filename, disposition_type)}

    if resolved.local_path is not None:
        return FileResponse(
            path=resolved.local_path,
            media_type=resolved.media_type,
            headers=headers,
            filename=resolved.filename,
            content_disposition_type=disposition_type,
        )

    return Response(
        content=resolved.content_bytes or b"",
        media_type=resolved.media_type,
        headers=headers,
    )


def _is_renderable(resolved: ResolvedFile) -> bool:
    media_type = (resolved.media_type or "").lower()
    return (
        media_type.startswith("text/")
        or media_type.startswith("image/")
        or media_type in {"application/json", "application/pdf"}
        or media_type in _PLAYABLE_MEDIA.values()
    )


_OFFICE_PREVIEW_SUFFIXES = {
    ".docx",
    ".xlsx",
    ".pptx",
}


_RENDERABLE_SUFFIXES = {
    ".html",
    ".htm",
    ".pdf",
    ".md",
    ".markdown",
    ".txt",
    ".json",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    *_PLAYABLE_MEDIA,
    *_OFFICE_PREVIEW_SUFFIXES,
}


def _is_office_previewable(resolved: ResolvedFile) -> bool:
    return Path(resolved.filename).suffix.lower() in _OFFICE_PREVIEW_SUFFIXES


def _embed_markdown_images(markdown_text: str, markdown_dir: Path) -> str:
    def replace_image(match: re.Match[str]) -> str:
        alt_text = match.group(1)
        image_ref = match.group(2).strip().strip('"').strip("'")
        if not image_ref or "://" in image_ref or image_ref.startswith("data:"):
            return match.group(0)

        image_path = (markdown_dir / image_ref).resolve()
        try:
            image_path.relative_to(markdown_dir.resolve())
        except ValueError:
            return match.group(0)
        if not image_path.exists() or not image_path.is_file():
            return match.group(0)

        media_type = _guess_media_type(image_path.name, "image/png")
        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        return f"![{alt_text}](data:{media_type};base64,{encoded})"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", replace_image, markdown_text)


def _markdown_to_html(markdown_text: str) -> str:
    try:
        import markdown2

        return str(markdown2.markdown(markdown_text, extras=["fenced-code-blocks", "tables", "break-on-newline"]))
    except Exception:
        escaped = html.escape(markdown_text)
        return f"<pre>{escaped}</pre>"


def _export_pdf_font_name() -> str:
    font_name = "STSong-Light"
    try:
        if font_name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(UnicodeCIDFont(font_name))
    except Exception:
        return "Helvetica"
    return font_name


def _safe_export_filename(title: str) -> str:
    normalized = re.sub(r"[\r\n\t]+", " ", (title or "Assistant Reply").strip())
    normalized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", normalized).strip(" ._")
    if not normalized:
        normalized = "Assistant Reply"
    return f"{normalized[:80]}.pdf"


def _paragraph_text_from_node(node: Any) -> str:
    try:
        text = node.get_text(" ", strip=True)
    except Exception:
        text = str(node)
    return html.escape(re.sub(r"\s+", " ", text).strip())


def _append_pdf_block(story: list[Any], node: Any, styles: dict[str, ParagraphStyle], available_width: float) -> None:
    name = getattr(node, "name", None)
    if not name:
        text = str(node).strip()
        if text:
            story.append(Paragraph(html.escape(text), styles["body"]))
        return

    if name in {"script", "style"}:
        return
    if name in {"html", "body", "article", "main", "section", "div"}:
        for child in getattr(node, "children", []):
            _append_pdf_block(story, child, styles, available_width)
        return
    if name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        level = int(name[1])
        style_name = "heading1" if level == 1 else "heading2" if level == 2 else "heading3"
        text = _paragraph_text_from_node(node)
        if text:
            story.append(Spacer(1, 3 * mm))
            story.append(Paragraph(text, styles[style_name]))
        return
    if name in {"p", "blockquote"}:
        text = _paragraph_text_from_node(node)
        if text:
            story.append(Paragraph(text, styles["quote" if name == "blockquote" else "body"]))
            story.append(Spacer(1, 1.8 * mm))
        return
    if name == "br":
        story.append(Spacer(1, 1.6 * mm))
        return
    if name == "hr":
        story.append(Spacer(1, 4 * mm))
        return
    if name == "pre":
        text = node.get_text("", strip=False).strip("\n")
        if text:
            story.append(Preformatted(text, styles["code"], maxLineLength=96))
            story.append(Spacer(1, 2 * mm))
        return
    if name in {"ul", "ol"}:
        ordered = name == "ol"
        item_index = 1
        for item in node.find_all("li", recursive=False):
            text = _paragraph_text_from_node(item)
            if text:
                bullet = f"{item_index}." if ordered else "*"
                story.append(Paragraph(text, styles["body"], bulletText=bullet))
                item_index += 1
        story.append(Spacer(1, 1.8 * mm))
        return
    if name == "table":
        rows: list[list[Any]] = []
        for row in node.find_all("tr"):
            cells = row.find_all(["th", "td"], recursive=False)
            if cells:
                rows.append([Paragraph(_paragraph_text_from_node(cell) or " ", styles["table"]) for cell in cells])
        if rows:
            column_count = max(len(row) for row in rows)
            for row in rows:
                while len(row) < column_count:
                    row.append(Paragraph(" ", styles["table"]))
            table = Table(rows, colWidths=[available_width / max(column_count, 1)] * column_count, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d7dce5")),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f4f8")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 5),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.append(table)
            story.append(Spacer(1, 3 * mm))
        return

    text = _paragraph_text_from_node(node)
    if text:
        story.append(Paragraph(text, styles["body"]))


def _build_message_pdf(title: str, content: str, body_html: Optional[str] = None) -> bytes:
    normalized_content = (content or "").strip()
    if not normalized_content and not (body_html or "").strip():
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            "content is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    font_name = _export_pdf_font_name()
    page_width, _page_height = A4
    left_margin = right_margin = 16 * mm
    available_width = page_width - left_margin - right_margin

    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "TasiBody",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10.5,
        leading=16,
        alignment=TA_LEFT,
        spaceAfter=4,
    )
    pdf_styles = {
        "title": ParagraphStyle("TasiTitle", parent=body, fontSize=18, leading=24, spaceAfter=10),
        "heading1": ParagraphStyle("TasiHeading1", parent=body, fontSize=16, leading=22, spaceAfter=7),
        "heading2": ParagraphStyle("TasiHeading2", parent=body, fontSize=14, leading=20, spaceAfter=6),
        "heading3": ParagraphStyle("TasiHeading3", parent=body, fontSize=12.5, leading=18, spaceAfter=5),
        "body": body,
        "quote": ParagraphStyle(
            "TasiQuote",
            parent=body,
            leftIndent=8 * mm,
            textColor=colors.HexColor("#4b5563"),
            borderColor=colors.HexColor("#00aa88"),
            borderWidth=0,
            borderPadding=4,
        ),
        "code": ParagraphStyle(
            "TasiCode",
            parent=body,
            fontName=font_name,
            fontSize=8.8,
            leading=12,
            backColor=colors.HexColor("#f3f5f8"),
            borderColor=colors.HexColor("#d8dee8"),
            borderWidth=0.35,
            borderPadding=6,
            splitLongWords=True,
        ),
        "table": ParagraphStyle("TasiTable", parent=body, fontSize=8.5, leading=12),
    }

    export_html = (body_html or "").strip() or _markdown_to_html(normalized_content)
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(export_html, "html.parser")
        root = soup.body or soup
        story: list[Any] = [Paragraph(html.escape((title or "Assistant Reply").strip() or "Assistant Reply"), pdf_styles["title"])]
        for child in root.children:
            _append_pdf_block(story, child, pdf_styles, available_width)
    except Exception:
        story = [
            Paragraph(html.escape((title or "Assistant Reply").strip() or "Assistant Reply"), pdf_styles["title"]),
            Preformatted(normalized_content, pdf_styles["code"], maxLineLength=96),
        ]

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=left_margin,
        rightMargin=right_margin,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
        title=(title or "Assistant Reply").strip() or "Assistant Reply",
        author="TASI Agents",
    )
    document.build(story)
    return buffer.getvalue()


def _build_office_preview_html(resolved: ResolvedFile) -> str:
    with tempfile.TemporaryDirectory(prefix="tasi_office_preview_") as temp_dir_name:
        temp_dir = Path(temp_dir_name)
        if resolved.local_path is not None:
            source_path = resolved.local_path
        else:
            source_path = temp_dir / resolved.filename
            source_path.write_bytes(resolved.content_bytes or b"")

        parser = OfficeParser(str(source_path), str(temp_dir / "parsed"))
        markdown_path_text, _images_dir = parser.parse()
        markdown_path = Path(markdown_path_text)
        markdown_text = markdown_path.read_text(encoding="utf-8")
        markdown_text = _embed_markdown_images(markdown_text, markdown_path.parent)
        body_html = _markdown_to_html(markdown_text)

    title = html.escape(resolved.filename)
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <style>
    :root {{
      color: #1a1a2e;
      background: #f5f6fb;
      font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    }}
    body {{
      margin: 0;
      background:
        linear-gradient(rgba(0, 170, 136, 0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(34, 102, 214, 0.035) 1px, transparent 1px),
        #f5f6fb;
      background-size: 28px 28px;
    }}
    main {{
      max-width: 1100px;
      margin: 0 auto;
      padding: 28px;
    }}
    header {{
      margin-bottom: 18px;
      padding: 18px 20px;
      background: #ffffff;
      border: 1px solid rgba(0, 0, 0, 0.09);
      border-radius: 16px;
      box-shadow: 0 18px 50px rgba(28, 40, 70, 0.1);
    }}
    h1 {{
      margin: 0;
      font-size: 20px;
      overflow-wrap: anywhere;
    }}
    article {{
      padding: 24px;
      background: #ffffff;
      border: 1px solid rgba(0, 0, 0, 0.09);
      border-radius: 16px;
      box-shadow: 0 18px 50px rgba(28, 40, 70, 0.1);
    }}
    h1, h2, h3 {{ color: #1a1a2e; }}
    p, li {{ line-height: 1.7; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 14px 0;
      overflow: auto;
    }}
    th, td {{
      padding: 9px 10px;
      border: 1px solid rgba(0, 0, 0, 0.12);
      vertical-align: top;
    }}
    th {{ background: rgba(0, 170, 136, 0.12); }}
    img {{
      max-width: 100%;
      height: auto;
      border-radius: 8px;
    }}
    pre {{
      overflow: auto;
      padding: 14px;
      background: #ebedf5;
      border-radius: 10px;
    }}
    hr {{
      border: 0;
      border-top: 1px solid rgba(0, 0, 0, 0.1);
      margin: 20px 0;
    }}
  </style>
</head>
<body>
  <main>
    <header><h1>{title}</h1></header>
    <article>{body_html}</article>
  </main>
</body>
</html>"""


def _build_office_preview_response(resolved: ResolvedFile) -> Response:
    try:
        content = _build_office_preview_html(resolved)
    except Exception as exc:
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_GET_INFO_FAILED,
            f"failed to render office preview: {exc}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return Response(
        content=content,
        media_type="text/html; charset=utf-8",
        headers={"Content-Disposition": _build_content_disposition(f"{resolved.filename}.html", "inline")},
    )


def _office_layout_response(user_id: str, resolved: ResolvedFile) -> Response:
    from src.agent.vm.office_preview import MAX_INPUT, render_in_sandbox

    try:
        if resolved.local_path is not None:
            with resolved.local_path.open("rb") as stream:
                source = stream.read(MAX_INPUT + 1)
        else:
            source = resolved.content_bytes or b""
        suffix = Path(resolved.filename).suffix.lower()
        pdf = render_in_sandbox(user_id, suffix, source)
    except (OSError, ValueError, RuntimeError, EOFError) as exc:
        logger.info("Office layout preview unavailable (%s)", type(exc).__name__)
        raise HTTPException(503, "Office layout preview unavailable") from None
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": _build_content_disposition(Path(resolved.filename).stem + ".pdf", "inline"),
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )


def _list_workspace_renderable_files(user_id: str, limit: int) -> list[dict[str, Any]]:
    workspace_root = get_user_workspace_root(user_id, create=False)
    if workspace_root is None or not workspace_root.exists():
        return []

    preferred_roots = [
        workspace_root / "travel" / "maps",
        workspace_root / "docs",
        workspace_root,
    ]
    candidates: list[dict[str, Any]] = []
    seen: set[Path] = set()
    workspace_root_resolved = workspace_root.resolve()

    for base_dir in preferred_roots:
        if not base_dir.exists() or not base_dir.is_dir():
            continue
        for file_path in base_dir.rglob("*"):
            if not file_path.is_file() or file_path in seen:
                continue
            seen.add(file_path)
            if file_path.suffix.lower() not in _RENDERABLE_SUFFIXES:
                continue
            try:
                stat = file_path.stat()
                relative_path = file_path.resolve().relative_to(workspace_root_resolved).as_posix()
                if _is_sensitive_workspace_path(Path(relative_path)):
                    continue
            except Exception:
                continue
            candidates.append(
                {
                    "name": file_path.name,
                    "relative_path": relative_path,
                    "size": int(stat.st_size),
                    "mtime": float(stat.st_mtime),
                }
            )

    candidates.sort(key=lambda item: item["mtime"], reverse=True)
    return candidates[:limit]


async def download_file_api(user_id: str, path: str = "", doc_id: str = ""):
    normalized_user_id = _require_user_id(user_id)
    resolved = _resolve_file(normalized_user_id, path=path, doc_id=doc_id)
    return _build_file_response(resolved, inline=False)


def _onlyoffice_file_data(resolved: ResolvedFile) -> tuple[str, bytes]:
    extension = Path(resolved.filename).suffix.lower().lstrip(".")
    if extension not in onlyoffice.DOCUMENT_TYPES:
        raise HTTPException(415, "Unsupported Office preview format")
    if resolved.local_path is not None:
        try:
            with resolved.local_path.open("rb") as stream:
                content = stream.read(onlyoffice.MAX_FILE_SIZE + 1)
        except OSError:
            raise HTTPException(404, "Office file is no longer available") from None
    else:
        content = resolved.content_bytes or b""
    if len(content) > onlyoffice.MAX_FILE_SIZE:
        raise HTTPException(413, "Office file is too large to preview")
    if not content.startswith(b"PK\x03\x04"):
        raise HTTPException(415, "Invalid Office file")
    return extension, content


def onlyoffice_config_api(user_id: str, preview: OfficePreviewRequest):
    owner = bind_user_id(user_id, self_only=True)
    viewer = onlyoffice.OnlyOffice.from_env()
    if viewer is None:
        return {"provider": "browser"}
    path, doc_id = preview.path.strip(), preview.doc_id.strip()
    resolved = _resolve_file(owner, path=path, doc_id=doc_id)
    extension, content = _onlyoffice_file_data(resolved)
    digest = hashlib.sha256(content).hexdigest()
    # The Docs cache must never join different users or revisions under one key.
    cache_identity = json.dumps([viewer.storage_url, owner, path, doc_id, resolved.filename, digest], ensure_ascii=False)
    key = hashlib.sha256(cache_identity.encode()).hexdigest()
    ticket = onlyoffice.issue_grant(database_client, owner, path, doc_id, digest)
    return viewer.editor_config(ticket, key, resolved.filename, extension, preview.language)


def onlyoffice_source_api(request: Request, ticket: str = ""):
    viewer = onlyoffice.OnlyOffice.from_env()
    if viewer is None:
        raise HTTPException(404, "Office preview is unavailable")
    key = onlyoffice.grant_key(ticket)
    viewer.authorize_download(request.headers.get("authorization", ""), ticket)
    grant = database_client.get(key)
    if not grant or grant["expires_at"] <= time.time():
        raise HTTPException(410, "Office preview link expired")
    resolved = _resolve_file(grant["user_id"], path=grant["path"], doc_id=grant["doc_id"])
    _, content = _onlyoffice_file_data(resolved)
    if hashlib.sha256(content).hexdigest() != grant["digest"]:
        raise HTTPException(410, "Office document changed. Open its preview again.")
    return Response(content, media_type=resolved.media_type, headers={
        "Content-Disposition": _build_content_disposition(resolved.filename, "attachment"),
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
    })


async def render_file_api(user_id: str, path: str = "", doc_id: str = "", layout: bool = False):
    normalized_user_id = _require_user_id(user_id)
    resolved = _resolve_file(normalized_user_id, path=path, doc_id=doc_id)
    if _is_office_previewable(resolved):
        if layout:
            return await run_in_threadpool(_office_layout_response, normalized_user_id, resolved)
        return await run_in_threadpool(_build_office_preview_response, resolved)
    if not _is_renderable(resolved):
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
            f"file type is not renderable inline: {resolved.media_type}",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return _build_file_response(resolved, inline=True)


async def export_message_pdf_api(request: ExportMessagePdfRequest):
    title = (request.title or "Assistant Reply").strip() or "Assistant Reply"
    pdf_bytes = _build_message_pdf(title, request.content, request.html)
    filename = _safe_export_filename(title)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": _build_content_disposition(filename, "attachment")},
    )


async def list_workspace_files_api(user_id: str, limit: int = 120):
    normalized_user_id = _require_user_id(user_id)
    normalized_limit = max(1, min(int(limit), 500))
    files = _list_workspace_renderable_files(normalized_user_id, normalized_limit)
    return WorkspaceFilesResponse(
        files=files,
        result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS,
        result_message="workspace files listed",
    )
