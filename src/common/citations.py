import hashlib
import json
import re
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import urlencode


Citation = Dict[str, Any]

_CITATION_MARK_RE = re.compile(r"\[\^?([A-Za-z0-9_.:-]+)\]")
_SENTENCE_BOUNDARY_RE = re.compile(r"[\u3002\uff01\uff1f.!?\n]")
_TRAILING_CITATION_MARKS_RE = re.compile(r"(?:\s*\[\^?[A-Za-z0-9_.:-]+\]\s*)+$")
_RAW_CITATION_PAYLOAD_START_RES = (
    re.compile(
        r"(?is)(?:^|[\r\n])\s*(?P<payload>(?:#{1,6}\s*)?"
        r"(?:citations?|references?|sources?|引用|参考来源|参考资料)\s*[:：]\s*"
        r"(?:```(?:json)?\s*)?\[\s*\{\s*\\?[\"']id\\?[\"']\s*:\s*\\?[\"']cite)"
    ),
    re.compile(
        r"(?is)(?:^|[\s\u3002\uff01\uff1f.!?;；:：])"
        r"(?P<payload>\[\s*\{\s*\\?[\"']id\\?[\"']\s*:\s*\\?[\"']cite)"
    ),
)
_RAW_CITATION_PAYLOAD_PREFIX_TARGETS = tuple(
    f"{label}{fence}[{{\"id\":\"cite"
    for label in (
        "",
        "citation:",
        "citations:",
        "reference:",
        "references:",
        "source:",
        "sources:",
        "引用:",
        "参考来源:",
        "参考资料:",
    )
    for fence in ("", "```", "```json")
)


def _clean_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _truncate(value: Any, limit: int = 1200) -> str:
    text = _clean_text(value)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "..."


def _stable_id(prefix: str, index: int, seed: Any = "") -> str:
    raw = _clean_text(seed)
    if not raw:
        return f"{prefix}_{index}"
    digest = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:8]
    return f"{prefix}_{index}_{digest}"


def _metadata_text(metadata: Dict[str, Any], *keys: str) -> str:
    for key in keys:
        value = metadata.get(key)
        if value is not None and str(value).strip():
            return str(value)
    return ""


def citation_title(citation: Dict[str, Any], fallback: str = "Source") -> str:
    metadata = citation.get("metadata") if isinstance(citation.get("metadata"), dict) else {}
    return _clean_text(
        citation.get("title")
        or citation.get("source_name")
        or _metadata_text(metadata, "doc_name", "filename", "title", "name", "url", "link", "href", "source_url")
        or fallback
    )


_METADATA_DUPLICATE_ALIASES: Dict[str, tuple[str, ...]] = {
    "title": ("doc_name", "filename", "title", "name"),
    "source_name": ("doc_name", "filename", "title", "name"),
    "chaptername": ("chaptername", "chapter_name"),
    "sectionname": ("sectionname", "section_name"),
    "doc_id": ("doc_id", "docId", "kn_doc_id"),
    "chunk_id": ("chunk_id", "chunkId", "record_id", "id"),
    "score": ("score", "_score", "similarity"),
    "url": ("url", "link", "href", "source_url"),
    "render_url": ("render_url", "renderUrl"),
    "download_url": ("download_url", "downloadUrl"),
}


def compact_citation_metadata_duplicates(citation: Citation) -> Citation:
    if not isinstance(citation, dict):
        return {}
    metadata = citation.get("metadata") if isinstance(citation.get("metadata"), dict) else {}
    if not metadata:
        return citation

    compacted = dict(citation)
    for key, aliases in _METADATA_DUPLICATE_ALIASES.items():
        if key not in compacted:
            continue
        if any(alias in metadata and metadata.get(alias) not in (None, "") for alias in aliases):
            compacted.pop(key, None)
    return compacted


def citation_prompt_instructions() -> str:
    return (
        "When using retrieved or tool-provided context, cite the exact source with its citation id "
        "in the form [^cite_1_93d182c9] immediately after the supported claim. Copy the full "
        "Citation ID exactly as shown in the context, including any hash suffix; do not shorten "
        "it to [^cite_1]. Use only citation ids that appear in the provided context. Do not invent citations. Do not output citation JSON, "
        "reference lists, source metadata, or the raw tool citations array in the assistant text; "
        "the application sends citation details separately."
    )


def _raw_citation_payload_start(text: str) -> Optional[int]:
    starts: List[int] = []
    for pattern in _RAW_CITATION_PAYLOAD_START_RES:
        match = pattern.search(text)
        if match:
            starts.append(match.start("payload"))
    return min(starts) if starts else None


def strip_raw_citation_payload(text: str) -> tuple[str, bool]:
    payload_start = _raw_citation_payload_start(str(text or ""))
    if payload_start is None:
        return str(text or ""), False
    return str(text or "")[:payload_start].rstrip(), True


def _normalize_citation_probe(text: str) -> str:
    normalized = str(text or "").lower()
    normalized = re.sub(r"^\s*#{1,6}\s*", "", normalized)
    normalized = re.sub(r"\s+", "", normalized)
    normalized = normalized.replace("\\", "").replace("'", '"').replace("：", ":")
    return normalized


def _looks_structural_citation_prefix(normalized: str) -> bool:
    return normalized.startswith("[") or normalized.startswith("```") or "[{" in normalized


def _looks_line_started_label_prefix(value: str, start: int, normalized: str) -> bool:
    if len(normalized) < 6:
        return False
    if start != 0 and not value[:start].endswith(("\n", "\r")):
        return False
    return any(target.startswith(normalized) and ":" in target for target in _RAW_CITATION_PAYLOAD_PREFIX_TARGETS)


def _possible_raw_citation_payload_suffix_start(text: str, max_probe_chars: int) -> Optional[int]:
    value = str(text or "")
    if not value:
        return None

    probe_start = max(0, len(value) - max_probe_chars)
    for start in range(probe_start, len(value)):
        normalized = _normalize_citation_probe(value[start:])
        if not normalized:
            continue
        if (
            not _looks_structural_citation_prefix(normalized)
            and ":" not in normalized
            and not _looks_line_started_label_prefix(value, start, normalized)
        ):
            continue
        if any(target.startswith(normalized) for target in _RAW_CITATION_PAYLOAD_PREFIX_TARGETS):
            return start
    return None


class CitationTextStreamFilter:
    """Suppress raw citation arrays that a model accidentally streams as answer text."""

    def __init__(self, tail_size: int = 64):
        self._max_probe_chars = max(64, tail_size)
        self._pending = ""
        self._suppressing = False

    def _emit_visible(self, visible: str) -> str:
        if not visible or not visible[-1].isspace():
            return visible

        stripped = visible.rstrip()
        if not stripped:
            self._pending = visible + self._pending
            return ""

        self._pending = visible[len(stripped) :] + self._pending
        return stripped

    @property
    def suppressing(self) -> bool:
        return self._suppressing

    def feed(self, text: Any) -> str:
        if self._suppressing:
            return ""

        self._pending += str(text or "")
        cleaned, removed = strip_raw_citation_payload(self._pending)
        if removed:
            self._pending = ""
            self._suppressing = True
            return cleaned

        suffix_start = _possible_raw_citation_payload_suffix_start(self._pending, self._max_probe_chars)
        if suffix_start is None:
            visible = self._pending
            self._pending = ""
            return self._emit_visible(visible)

        visible = self._pending[:suffix_start]
        self._pending = self._pending[suffix_start:]
        return self._emit_visible(visible)

    def finish(self) -> str:
        if self._suppressing:
            self._pending = ""
            return ""

        pending = self._pending
        self._pending = ""
        cleaned, _removed = strip_raw_citation_payload(pending)
        return cleaned


def citations_from_kb_references(reference_list: Iterable[Dict[str, Any]], *, prefix: str = "cite") -> List[Citation]:
    citations: List[Citation] = []
    for index, item in enumerate(reference_list or [], start=1):
        if not isinstance(item, dict):
            continue
        metadata = dict(item.get("metadata") if isinstance(item.get("metadata"), dict) else {})
        for key in ("url", "render_url", "download_url", "filename", "doc_name", "path", "source_path"):
            if item.get(key) and not metadata.get(key):
                metadata[key] = item[key]
        content = _truncate(item.get("content") or item.get("text") or item.get("snippet") or "")
        if not content:
            continue
        title = (
            metadata.get("doc_name")
            or metadata.get("filename")
            or metadata.get("title")
            or item.get("title")
            or f"Doc {index}"
        )
        doc_id = metadata.get("doc_id") or metadata.get("docId") or metadata.get("kn_doc_id") or item.get("doc_id") or item.get("docId") or item.get("kn_doc_id") or ""
        chunk_id = (
            item.get("chunk_id")
            or item.get("chunkId")
            or metadata.get("chunk_id")
            or metadata.get("chunkId")
            or metadata.get("id")
            or item.get("id")
            or ""
        )
        if item.get("title") and not metadata.get("title"):
            metadata["title"] = item.get("title")
        if item.get("chaptername") and not metadata.get("chaptername"):
            metadata["chaptername"] = item.get("chaptername")
        if item.get("sectionname") and not metadata.get("sectionname"):
            metadata["sectionname"] = item.get("sectionname")
        if doc_id and not metadata.get("doc_id"):
            metadata["doc_id"] = doc_id
        if chunk_id and not metadata.get("chunk_id"):
            metadata["chunk_id"] = chunk_id
        score = item.get("score") or item.get("similarity") or metadata.get("score")
        if score is not None and metadata.get("score") is None:
            metadata["score"] = score
        seed = "|".join([str(doc_id), str(chunk_id), str(title), content[:160]])
        citation_id = _stable_id(prefix, index, seed)
        citations.append(
            compact_citation_metadata_duplicates(
                {
                    "id": citation_id,
                    "index": len(citations) + 1,
                    "type": "kb_chunk",
                    "content": content,
                    "source_highlight": content,
                    "metadata": metadata,
                }
            )
        )
    return citations


def format_kb_context(reference_list: Iterable[Dict[str, Any]], citations: Iterable[Citation]) -> str:
    citation_list = list(citations or [])
    if not citation_list:
        return "No relevant knowledge base content was retrieved."

    sections: List[str] = []
    for citation in citation_list:
        metadata = citation.get("metadata") if isinstance(citation.get("metadata"), dict) else {}
        header_parts = [citation_title(citation)]
        chapter_name = _metadata_text(metadata, "chaptername", "chapter_name")
        section_name = _metadata_text(metadata, "sectionname", "section_name")
        if chapter_name:
            header_parts.append(chapter_name)
        if section_name:
            header_parts.append(section_name)
        header = " / ".join(header_parts)
        sections.append(f"Citation ID: {citation['id']} | {header}\n{citation.get('content') or ''}")
    return "\n\n".join(sections) if sections else "No relevant knowledge base content was retrieved."


def citations_from_session_context(history: Optional[Iterable[Dict[str, Any]]]) -> List[Citation]:
    citations: List[Citation] = []
    for record in history or []:
        if not isinstance(record, dict):
            continue
        record_type = str(record.get("type") or record.get("record_type") or "").strip()
        extra = record.get("extra") if isinstance(record.get("extra"), dict) else {}
        attachments = extra.get("attachments") if isinstance(extra, dict) else []
        if record_type != "session_context" and not attachments:
            continue
        for attachment in attachments or []:
            if not isinstance(attachment, dict):
                continue
            filename = _clean_text(attachment.get("filename") or attachment.get("name") or "attachment")
            doc_id = str(attachment.get("doc_id") or attachment.get("docId") or "")
            kind = "image_attachment" if attachment.get("kind") == "image" else "session_document"
            citation_id = _stable_id("session", len(citations) + 1, doc_id or filename)
            metadata = dict(attachment)
            metadata.setdefault("filename", filename)
            if doc_id:
                metadata.setdefault("doc_id", doc_id)
            citations.append(
                compact_citation_metadata_duplicates(
                    {
                        "id": citation_id,
                        "index": len(citations) + 1,
                        "type": kind,
                        "content": _truncate(record.get("text") or record.get("content") or filename, 800),
                        "source_highlight": _truncate(record.get("text") or record.get("content") or filename, 800),
                        "metadata": metadata,
                    }
                )
            )
    return citations


def _coerce_json(value: Any) -> Any:
    if isinstance(value, (dict, list)):
        return value
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    fenced = re.fullmatch(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if fenced:
        text = fenced.group(1)
    if text.startswith("stdout:\n"):
        text = text[len("stdout:\n"):]
    try:
        return json.loads(text)
    except Exception:
        return None


def _citation_from_web_item(item: Dict[str, Any], index: int) -> Optional[Citation]:
    url = _clean_text(item.get("url") or item.get("link") or item.get("href") or item.get("source_url"))
    title = _clean_text(item.get("title") or item.get("name") or url or f"Web page {index}")
    content = _truncate(item.get("content") or item.get("text") or item.get("snippet") or item.get("summary") or "")
    if not re.match(r"^https?://", url, re.IGNORECASE):
        return None
    citation_id = _stable_id("web", index, url or f"{title}|{content[:160]}")
    return compact_citation_metadata_duplicates(
        {
            "id": citation_id,
            "index": index,
            "type": "webpage",
            "content": content or title,
            "source_highlight": content or title,
            "metadata": dict(item),
        }
    )


def citation_source_links(citations: Iterable[Citation], *, user_id: str = "") -> List[Citation]:
    linked: List[Citation] = []
    for citation in citations:
        item = dict(citation)
        metadata = dict(item.get("metadata") or {})
        doc_id = item.get("doc_id") or _metadata_text(metadata, "doc_id", "docId", "kn_doc_id")
        path = _metadata_text(metadata, "source_path", "path")
        if user_id and (doc_id or (path and item.get("type") == "document")):
            query = urlencode({"user_id": user_id, **({"doc_id": doc_id} if doc_id else {"path": path})})
            metadata.setdefault("render_url", item.get("render_url") or f"/file/render?{query}")
            metadata.setdefault("download_url", item.get("download_url") or f"/file/download?{query}")
        if metadata:
            item["metadata"] = metadata
        linked.append(compact_citation_metadata_duplicates(item))
    return linked


def extract_citations_from_tool_content(
    content: Any, *, tool_name: str = "", tool_args: Optional[Dict[str, Any]] = None, user_id: str = ""
) -> List[Citation]:
    citations: List[Citation] = []
    args = tool_args or {}

    def visit(value: Any, depth: int = 0) -> None:
        if depth > 6:
            return
        payload = _coerce_json(value)
        if payload is None:
            if not isinstance(value, str):
                return
            # Only explicit source links from successful tool output become web references.
            for match in re.finditer(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)", value):
                citation = _citation_from_web_item({"title": match.group(1), "url": match.group(2), "content": match.group(1)}, len(citations) + 1)
                if citation:
                    citations.append(citation)
            for match in re.finditer(r"(?im)^\s*(?:-\s*)?(?:Page URL|URL|Source URL|Source):\s*(https?://\S+)", value):
                citation = _citation_from_web_item({"url": match.group(1), "content": value}, len(citations) + 1)
                if citation:
                    citations.append(citation)
            return
        if isinstance(payload, list):
            for item in payload:
                visit(item, depth + 1)
            return
        if not isinstance(payload, dict):
            return
        existing = payload.get("citations")
        if isinstance(existing, list) and existing:
            citations.extend(compact_citation_metadata_duplicates(item) for item in existing if isinstance(item, dict) and item.get("id"))
            return
        metadata = dict(payload.get("metadata") or {}) if isinstance(payload.get("metadata", {}), dict) else {}
        metadata.update({key: payload[key] for key in ("url", "link", "href", "source_url", "title") if payload.get(key)})
        body = payload.get("content") or payload.get("text") or payload.get("snippet") or payload.get("summary") or ""
        if isinstance(body, str):
            web = _citation_from_web_item({**metadata, "content": body}, len(citations) + 1)
            if web:
                citations.append(web)
                return
            if any(payload.get(key) or metadata.get(key) for key in ("doc_id", "docId", "kn_doc_id", "doc_name", "filename", "path", "source_path")):
                docs = citations_from_kb_references([payload], prefix="doc")
                for doc in docs:
                    doc["type"] = "document"
                citations.extend(docs)
                if docs:
                    return
        for key in ("reference_list", "items", "results", "pages", "documents", "data", "result", "output", "stdout", "structuredContent", "content", "text"):
            child = payload.get(key)
            if isinstance(child, (dict, list, str)):
                visit(child, depth + 1)

    visit(content)
    if tool_name == "read_file" and args.get("path") and str(content or "").strip():
        path = str(args["path"])
        filename = path.replace("\\", "/").rsplit("/", 1)[-1]
        citations.extend(citations_from_kb_references([{"content": str(content), "metadata": {"filename": filename, "source_path": path}}], prefix="file"))
        citations[-1]["type"] = "document"
    elif not citations and args.get("url") and re.search(r"fetch|browse|search|web|crawl|navigate", tool_name, re.IGNORECASE):
        citation = _citation_from_web_item({"url": args["url"], "content": str(content or "")}, 1)
        if citation:
            citations.append(citation)
    unique: List[Citation] = []
    seen: set[str] = set()
    for citation in citations:
        if citation.get("id") not in seen:
            unique.append(citation)
            seen.add(citation.get("id"))
    return citation_source_links(unique, user_id=user_id)


def merge_citations(*groups: Iterable[Citation]) -> List[Citation]:
    merged: List[Citation] = []
    seen: set[str] = set()
    for group in groups:
        for citation in group or []:
            if not isinstance(citation, dict):
                continue
            citation_id = str(citation.get("id") or "").strip()
            if not citation_id or citation_id in seen:
                continue
            item = dict(citation)
            item["index"] = len(merged) + 1
            merged.append(compact_citation_metadata_duplicates(item))
            seen.add(citation_id)
    return merged


def _citation_marker_aliases(citation: Citation) -> set[str]:
    aliases: set[str] = set()
    citation_id = str(citation.get("id") or "").strip()
    if citation_id:
        aliases.add(citation_id)
        match = re.match(r"^(cite_\d+)(?:[_.:-].*)?$", citation_id)
        if match:
            aliases.add(match.group(1))

    index = citation.get("index")
    if index is not None:
        try:
            aliases.add(f"cite_{int(index)}")
        except (TypeError, ValueError):
            pass
    return {alias for alias in aliases if alias}


def normalize_answer_citation_markers(answer: str, citations: Iterable[Citation]) -> str:
    alias_to_id: Dict[str, str] = {}
    ambiguous_aliases: set[str] = set()

    for citation in citations or []:
        if not isinstance(citation, dict):
            continue
        citation_id = str(citation.get("id") or "").strip()
        if not citation_id:
            continue
        for alias in _citation_marker_aliases(citation):
            existing = alias_to_id.get(alias)
            if existing and existing != citation_id:
                ambiguous_aliases.add(alias)
                alias_to_id.pop(alias, None)
            elif alias not in ambiguous_aliases:
                alias_to_id[alias] = citation_id

    if not alias_to_id:
        return str(answer or "")

    def replace_marker(match: re.Match[str]) -> str:
        marker_id = match.group(1)
        citation_id = alias_to_id.get(marker_id)
        return f"[^{citation_id}]" if citation_id else match.group(0)

    return _CITATION_MARK_RE.sub(replace_marker, str(answer or ""))


def annotate_used_citations(answer: str, citations: Iterable[Citation]) -> List[Citation]:
    citation_list = list(citations or [])
    answer_text = normalize_answer_citation_markers(str(answer or ""), citation_list)
    annotated: List[Citation] = []
    for citation in citation_list:
        item = dict(citation)
        citation_id = str(item.get("id") or "")
        matches = [match for match in _CITATION_MARK_RE.finditer(answer_text) if match.group(1) == citation_id]
        used = bool(matches)
        item["used"] = used
        if used:
            highlights: List[str] = []
            for match in matches:
                before = _TRAILING_CITATION_MARKS_RE.sub("", answer_text[: match.start()]).rstrip()
                boundaries = [
                    boundary.end()
                    for boundary in _SENTENCE_BOUNDARY_RE.finditer(before)
                    if boundary.end() < len(before)
                ]
                start = boundaries[-1] if boundaries else max(0, len(before) - 180)
                highlight = _clean_text(before[start:])
                if highlight and highlight not in highlights:
                    highlights.append(highlight)
            if highlights:
                item["answer_highlights"] = highlights
                if not item.get("answer_highlight"):
                    item["answer_highlight"] = highlights[0]
        annotated.append(item)
    return annotated
