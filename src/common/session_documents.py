import base64
import json
import mimetypes
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from src.api.base_api import BaseResponse
from src.common import ConversationOperResultCode, S3Conn, database_client, logger
from src.common.history import append_history_record
from src.doc_processor.parser.office_parser import OfficeParser
from src.doc_processor.parser.text_parser import is_text_document, TextParser
from src.doc_processor.parser.image_parser import is_image_document


SESSION_CONTEXT_RECORD_TYPE = "session_context"
SESSION_CONTEXT_MAX_CHARS = 40000
SESSION_CONTEXT_MAX_IMAGES = 6
SESSION_CONTEXT_MAX_IMAGE_BYTES = 8 * 1024 * 1024


class SessionContextDoc(BaseModel):
    doc_id: str
    filename: str
    status: str
    char_count: int = 0
    message: str = ""


class SessionContextAddResponse(BaseResponse):
    docs: List[SessionContextDoc] = []


def _coerce_doc_info(raw_doc_info: Any) -> Dict[str, Any]:
    if isinstance(raw_doc_info, bytes):
        raw_doc_info = raw_doc_info.decode("utf-8")
    if isinstance(raw_doc_info, str):
        return json.loads(raw_doc_info)
    if isinstance(raw_doc_info, dict):
        return raw_doc_info
    return {}


def bind_local_chat_attachments(user_id: str, session_id: str, doc_ids: List[str]) -> List[Dict[str, Any]]:
    attachments = []
    for doc_id in dict.fromkeys(doc_ids):
        info = _coerce_doc_info(database_client.hget(f"documents_{user_id}", doc_id))
        if info.get("user_id") != user_id or info.get("doc_id") != doc_id or not info.get("doc_name"):
            raise ValueError("Attachment not available to this user")
        name = info["doc_name"]
        attachments.append({"doc_id": doc_id, "filename": name, "size_bytes": info.get("size"),
                            "kind": "image" if is_image_document(name) else "document"})
    add_docs_to_session_context(user_id=user_id, session_id=session_id,
                                doc_ids=list(dict.fromkeys(doc_ids)), attachments=attachments)
    return attachments


def _read_s3_document(location: str) -> bytes:
    bucket, _, key = location.partition("/")
    if not bucket or not key:
        raise ValueError(f"invalid s3 doc location: {location}")
    content = S3Conn().get(bucket, key)
    if content is None:
        raise FileNotFoundError(f"s3 document not found: {location}")
    return content


def _guess_image_media_type(filename: str, fallback: str = "image/png") -> str:
    media_type, _ = mimetypes.guess_type(filename)
    if media_type and media_type.startswith("image/"):
        return media_type
    return fallback


def _read_document_bytes(doc_info: Dict[str, Any]) -> bytes:
    store_mode = str(doc_info.get("doc_store_mode") or "local").strip().lower()
    location = str(doc_info.get("doc_location") or "").strip()
    if store_mode == "local":
        path = Path(location)
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"document file not found: {doc_info.get('doc_name') or location}")
        return path.read_bytes()
    if store_mode == "s3":
        return _read_s3_document(location)
    raise ValueError(f"unsupported doc_store_mode: {store_mode}")


def normalize_image_content_part(image: Any, *, default_media_type: str = "image/png") -> Optional[Dict[str, Any]]:
    if not image:
        return None

    if isinstance(image, dict):
        if image.get("type") == "image_url" and isinstance(image.get("image_url"), dict):
            url = str(image["image_url"].get("url") or "").strip()
            if url:
                return {"type": "image_url", "image_url": {"url": url}}

        raw_url = image.get("url")
        if isinstance(raw_url, str) and raw_url.strip():
            return {"type": "image_url", "image_url": {"url": raw_url.strip()}}

        data = image.get("data") or image.get("base64") or image.get("content") or image.get("image_data")
        media_type = str(image.get("mime_type") or image.get("media_type") or default_media_type).strip()
        if data:
            return normalize_image_content_part(str(data), default_media_type=media_type)
        return None

    if isinstance(image, str):
        value = image.strip()
        if not value:
            return None
        if value.startswith("data:image/") or value.startswith("http://") or value.startswith("https://"):
            return {"type": "image_url", "image_url": {"url": value}}
        media_type = default_media_type if default_media_type.startswith("image/") else "image/png"
        return {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{value}"}}

    return None


def collect_session_image_content_parts(
    *,
    user_id: str,
    history: Optional[List[Dict[str, Any]]],
    max_images: int = SESSION_CONTEXT_MAX_IMAGES,
    max_image_bytes: int = SESSION_CONTEXT_MAX_IMAGE_BYTES,
    citation_ids: Optional[Dict[str, str]] = None,
) -> List[Dict[str, Any]]:
    if max_images <= 0:
        return []

    seen_doc_ids: set[str] = set()
    candidates: List[Dict[str, Any]] = []
    for record in history or []:
        if not isinstance(record, dict):
            continue
        extra = record.get("extra")
        if not isinstance(extra, dict):
            continue
        attachments = extra.get("attachments")
        if not isinstance(attachments, list):
            continue
        for attachment in attachments:
            if not isinstance(attachment, dict):
                continue
            doc_id = str(attachment.get("doc_id") or "").strip()
            if not doc_id or doc_id in seen_doc_ids:
                continue
            kind = str(attachment.get("kind") or "").strip().lower()
            filename = str(attachment.get("filename") or attachment.get("name") or doc_id)
            if kind and kind != "image" and not is_image_document(filename):
                continue
            seen_doc_ids.add(doc_id)
            candidates.append({"doc_id": doc_id, "filename": filename, "attachment": attachment})

    content_parts: List[Dict[str, Any]] = []
    for item in candidates[-max_images:]:
        doc_id = str(item["doc_id"])
        try:
            raw_doc_info = database_client.hget(f"documents_{user_id}", doc_id)
            if not raw_doc_info:
                continue
            doc_info = _coerce_doc_info(raw_doc_info)
            filename = str(doc_info.get("doc_name") or item.get("filename") or doc_id)
            if str(doc_info.get("doc_type") or "").lower() != "image" and not is_image_document(filename):
                continue
            image_bytes = _read_document_bytes(doc_info)
            if max_image_bytes > 0 and len(image_bytes) > max_image_bytes:
                logger.warning("Skipping session image %s because it is larger than %s bytes", filename, max_image_bytes)
                continue
            media_type = str(doc_info.get("content_type") or "").strip()
            if not media_type.startswith("image/"):
                media_type = _guess_image_media_type(filename)
            encoded = base64.b64encode(image_bytes).decode("ascii")
            citation_id = (citation_ids or {}).get(doc_id)
            label = f"Citation ID: {citation_id} | " if citation_id else ""
            content_parts.append({"type": "text", "text": f"{label}Session image attachment: {filename}"})
            content_parts.append({"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{encoded}"}})
        except Exception as e:
            logger.warning("Failed to attach session image %s to LLM context: %s", doc_id, e)

    return content_parts


def _local_doc_path(doc_info: Dict[str, Any], temp_dir: Path) -> Path:
    filename = str(doc_info.get("doc_name") or "document")
    store_mode = str(doc_info.get("doc_store_mode") or "local").strip().lower()
    location = str(doc_info.get("doc_location") or "").strip()
    if store_mode == "local":
        path = Path(location)
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"document file not found: {filename}")
        return path
    if store_mode == "s3":
        path = temp_dir / filename
        path.write_bytes(_read_s3_document(location))
        return path
    raise ValueError(f"unsupported doc_store_mode: {store_mode}")


def _extract_pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages: List[str] = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(f"## Page {index}\n{text}")
        return "\n\n".join(pages).strip() or "(No extractable PDF text found.)"
    except Exception as e:
        logger.warning("Failed to extract PDF text from %s: %s", path, e)
        return f"(PDF text extraction failed: {e})"


def _extract_office_text(path: Path, output_dir: Path) -> str:
    parser = OfficeParser(str(path), str(output_dir))
    markdown_path, _images_dir = parser.parse()
    return Path(markdown_path).read_text(encoding="utf-8", errors="ignore").strip()


def _extract_text_document(path: Path, output_dir: Path) -> str:
    parser = TextParser(str(path), str(output_dir))
    markdown_path, _images_dir = parser.parse()
    return Path(markdown_path).read_text(encoding="utf-8", errors="ignore").strip()


def _extract_image_context(path: Path) -> str:
    return (
        f"Image attachment: {path.name}\n"
        "No OCR text was extracted. Use this as a visual attachment reference; "
        "the file is available through the session attachment preview/download links."
    )


def _extract_document_context(path: Path, output_dir: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf_text(path)
    if suffix in {".docx", ".xlsx", ".pptx"}:
        return _extract_office_text(path, output_dir)
    if suffix in {".doc", ".xls", ".ppt"}:
        return f"Legacy Office file {path.name} was uploaded, but native parsing supports .docx/.xlsx/.pptx. Please convert it if full content is needed."
    if suffix in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".svg"}:
        return _extract_image_context(path)
    if is_text_document(path.name):
        return _extract_text_document(path, output_dir)
    return f"Unsupported attachment type for session context extraction: {suffix or '(no extension)'}"


def _render_session_context(docs: List[Dict[str, Any]], excerpts: Dict[str, Dict[str, int]]) -> str:
    lines: List[str] = [
        "## Session Document Context",
        "The user uploaded these documents for the current session. Treat them as user-provided source material when relevant.",
    ]
    used_chars = 0
    for item in docs:
        filename = str(item.get("filename") or "document")
        content = str(item.get("content") or "").strip()
        if not content:
            continue
        remaining = max(0, SESSION_CONTEXT_MAX_CHARS - used_chars)
        if remaining <= 0:
            lines.append("", "<!-- additional session documents omitted because of context limit -->")
            break
        clipped = content[:remaining].rstrip()
        doc_id = item.get("doc_id")
        lines.extend(["", f"### {filename}", "```markdown"])
        if doc_id and item.get("has_source_text"):
            start = sum(len(line) + 1 for line in lines)
            excerpts[doc_id] = {"start": start, "end": start + len(clipped)}
        if len(content) > remaining:
            clipped = f"{clipped}\n<!-- truncated -->"
        lines.extend([clipped, "```"])
        if item.get("doc_id"):
            from src.agent.sandbox.files import attachment_path
            lines.append("Sandbox relative file path (automatically imported when sandbox execution is enabled): "
                         + attachment_path(str(item["doc_id"]), filename))
        used_chars += len(clipped)
    return "\n".join(lines).strip()


def add_docs_to_session_context(
    *,
    user_id: str,
    session_id: str,
    doc_ids: List[str],
    attachments: Optional[List[Dict[str, Any]]] = None,
) -> SessionContextAddResponse:
    clean_user_id = (user_id or "").strip()
    clean_session_id = (session_id or "").strip()
    if not clean_user_id or not clean_session_id:
        raise ValueError("user_id and session_id are required")

    docs_for_prompt: List[Dict[str, Any]] = []
    doc_results: List[SessionContextDoc] = []
    with tempfile.TemporaryDirectory(prefix="tasi_session_docs_") as temp_dir_name:
        temp_dir = Path(temp_dir_name)
        for doc_id in doc_ids:
            clean_doc_id = str(doc_id or "").strip()
            if not clean_doc_id:
                continue
            try:
                raw_doc_info = database_client.hget(f"documents_{clean_user_id}", clean_doc_id)
                if not raw_doc_info:
                    raise FileNotFoundError(f"document not found: {clean_doc_id}")
                doc_info = _coerce_doc_info(raw_doc_info)
                filename = str(doc_info.get("doc_name") or clean_doc_id)
                path = _local_doc_path(doc_info, temp_dir)
                content = _extract_document_context(path, temp_dir / "parsed" / clean_doc_id)
                suffix = path.suffix.lower()
                has_source_text = (
                    suffix in {".pdf", ".docx", ".xlsx", ".pptx"} or is_text_document(path.name)
                ) and not content.startswith(("(PDF text extraction failed:", "(No extractable PDF text"))
                docs_for_prompt.append({"doc_id": clean_doc_id, "filename": filename, "content": content,
                                        "has_source_text": has_source_text})
                doc_results.append(
                    SessionContextDoc(
                        doc_id=clean_doc_id,
                        filename=filename,
                        status="ready",
                        char_count=len(content),
                        message="added to session context",
                    )
                )
            except Exception as e:
                logger.exception("Failed to add doc_id %s to session context", clean_doc_id)
                doc_results.append(
                    SessionContextDoc(
                        doc_id=clean_doc_id,
                        filename=clean_doc_id,
                        status="failed",
                        message=str(e),
                    )
                )

    excerpts: Dict[str, Dict[str, int]] = {}
    context_text = _render_session_context(docs_for_prompt, excerpts)
    if docs_for_prompt and context_text:
        append_history_record(
            SESSION_CONTEXT_RECORD_TYPE,
            context_text,
            user_id=clean_user_id,
            session_id=clean_session_id,
            source="session_document_context",
            extra={
                "doc_ids": [doc["doc_id"] for doc in docs_for_prompt],
                "attachments": attachments or [],
                "source_excerpts": excerpts,
            },
        )

    return SessionContextAddResponse(
        result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
        result_message="Session context updated",
        docs=doc_results,
    )


def render_session_context_from_history(
    history: Optional[List[Dict[str, Any]]],
    max_chars: int = SESSION_CONTEXT_MAX_CHARS,
    max_docs: int = 10,
) -> str:
    if max_docs <= 0:
        return ""

    records = [
        str(record.get("text") or "").strip()
        for record in history or []
        if isinstance(record, dict) and record.get("type") == SESSION_CONTEXT_RECORD_TYPE and str(record.get("text") or "").strip()
    ]
    if not records:
        return ""

    lines: List[str] = []
    used_chars = 0
    for text in records[-max_docs:]:
        remaining = max(0, max_chars - used_chars)
        if remaining <= 0:
            break
        clipped = text[:remaining]
        lines.append(clipped)
        used_chars += len(clipped)
    return "\n\n".join(lines).strip()
