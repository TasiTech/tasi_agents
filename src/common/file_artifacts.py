from __future__ import annotations

import difflib
from pathlib import Path
import re
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, quote, urlparse


FILE_RENDER_URL_RE = re.compile(r"(https?://[^\s)]+/file/render\?[^\s)]+|/file/render\?[^\s)]+)")
FILE_DOWNLOAD_URL_RE = re.compile(r"(https?://[^\s)]+/file/download\?[^\s)]+|/file/download\?[^\s)]+)")
FILE_ANY_URL_RE = re.compile(r"(https?://[^\s)]+/file/(?:render|download)\?[^\s)]+|/file/(?:render|download)\?[^\s)]+)")
TENCENT_ROUTE_URL_RE = re.compile(r"(https?://apis\.map\.qq\.com/uri/v1/routeplan\?[^\s)]+|qqmap://map/routeplan\?[^\s)]+)", re.IGNORECASE)
WORKSPACE_FILE_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_./=&?-])((?:travel/maps|docs|travel|output|workspace)/[A-Za-z0-9._/\- ]+\.(?:html|htm|pdf|md|markdown|txt|json|svg|png|jpg|jpeg|gif|webp))(?![A-Za-z0-9_./-])",
    re.IGNORECASE,
)
WORKSPACE_DIR_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_./=&?-])((?:travel/maps|docs|travel|output|workspace)/[A-Za-z0-9._/\- ]+/)(?![A-Za-z0-9_./-])",
    re.IGNORECASE,
)
WINDOWS_PATH_RE = re.compile(r"[A-Za-z]:[\\/][^\n\r`\"'<>|]+")
BARE_RENDERABLE_FILE_RE = re.compile(
    r"(?<![A-Za-z0-9_.\\/\-])([A-Za-z0-9][A-Za-z0-9._ \-]*\.(?:html|htm|pdf|md|markdown|txt|json|svg|png|jpg|jpeg|gif|webp))(?![A-Za-z0-9_.\\/\-])",
    re.IGNORECASE,
)

RENDERABLE_SUFFIXES = {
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
}

NON_ACTIONABLE_PATH_CONTEXT_KEYWORDS = (
    "示例",
    "example",
    "例如",
    "样例",
    "路径示例",
    "文件路径示例",
    "示意",
)


def is_renderable_file_name(file_name: str) -> bool:
    return Path(str(file_name or "")).suffix.lower() in RENDERABLE_SUFFIXES


def sanitize_workspace_relative_path(path: str) -> str:
    normalized = str(path or "").strip().replace("\\", "/")
    normalized = normalized.strip("`\"'")
    normalized = normalized.rstrip("`\"')].,;:!?，。；：！？")
    return normalized.strip()


def _looks_like_example_path(text: str, match_start: int) -> bool:
    raw_text = str(text or "")
    prefix = raw_text[max(0, match_start - 24):match_start].lower()
    return any(keyword.lower() in prefix for keyword in NON_ACTIONABLE_PATH_CONTEXT_KEYWORDS)


def normalize_workspace_relative_path(path: str) -> str:
    normalized = sanitize_workspace_relative_path(path).lstrip("/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    if normalized.lower() == "workspace":
        return ""
    if normalized.lower().startswith("workspace/"):
        return normalized.split("/", 1)[1].strip()
    return normalized


def candidate_workspace_relative_paths(path: str) -> List[str]:
    raw = sanitize_workspace_relative_path(path).lstrip("/")
    while raw.startswith("./"):
        raw = raw[2:]

    candidates: List[str] = []
    for candidate in (raw, normalize_workspace_relative_path(raw)):
        if candidate and candidate not in candidates:
            candidates.append(candidate)
    marker = "/workspace/"
    marker_index = raw.lower().rfind(marker)
    if marker_index >= 0:
        tail = raw[marker_index + len(marker):].strip("/")
        _owner, separator, relative_after_owner = tail.partition("/")
        if separator and relative_after_owner and relative_after_owner not in candidates:
            candidates.append(relative_after_owner)
    return candidates


def resolve_existing_workspace_relative_path(path: str, workspace_root: Path | None) -> str:
    if workspace_root is None:
        return ""

    resolved_root = workspace_root.resolve()
    for candidate in candidate_workspace_relative_paths(path):
        target = (resolved_root / candidate).resolve()
        try:
            target.relative_to(resolved_root)
        except ValueError:
            continue
        if target.exists() and target.is_file():
            return candidate

    normalized = normalize_workspace_relative_path(path)
    normalized_path = Path(normalized)
    candidate_dir = (resolved_root / normalized_path.parent).resolve()
    try:
        candidate_dir.relative_to(resolved_root)
    except ValueError:
        return ""

    sibling_names: List[str] = []
    if candidate_dir.exists() and candidate_dir.is_dir():
        for entry in sorted(candidate_dir.iterdir()):
            if entry.is_file():
                sibling_names.append(entry.name)

    if not sibling_names:
        return ""

    matches = difflib.get_close_matches(normalized_path.name, sibling_names, n=1, cutoff=0.35)
    if not matches:
        return ""
    matched = normalized_path.parent / matches[0]
    return matched.as_posix()


def resolve_workspace_relative_path(path: str, workspace_root: Path | None) -> str:
    existing = resolve_existing_workspace_relative_path(path, workspace_root)
    if existing:
        return existing
    return normalize_workspace_relative_path(path)


def normalize_file_url(url: str, api_root_url: str = "") -> str:
    normalized = str(url or "").strip()
    if not normalized:
        return ""
    if normalized.startswith("/file/") and api_root_url:
        return f"{api_root_url.rstrip('/')}{normalized}"
    return normalized


def parse_file_url(url: str) -> Dict[str, str]:
    normalized = str(url or "").strip()
    if not normalized:
        return {}
    parsed = urlparse(normalized)
    route_path = parsed.path or ""
    if not route_path.endswith("/file/render") and not route_path.endswith("/file/download"):
        return {}
    query = parse_qs(parsed.query)
    return {
        "kind": "render" if route_path.endswith("/file/render") else "download",
        "user_id": str((query.get("user_id") or [""])[0] or "").strip(),
        "path": str((query.get("path") or [""])[0] or "").strip(),
        "doc_id": str((query.get("doc_id") or [""])[0] or "").strip(),
    }


def build_file_render_url(*, api_root_url: str, user_id: str, path: str = "", doc_id: str = "") -> str:
    base = f"{api_root_url.rstrip('/')}/file/render"
    if path:
        return f"{base}?user_id={quote(user_id)}&path={quote(path)}"
    if doc_id:
        return f"{base}?user_id={quote(user_id)}&doc_id={quote(doc_id)}"
    return ""


def build_file_download_url(*, api_root_url: str, user_id: str, path: str = "", doc_id: str = "") -> str:
    base = f"{api_root_url.rstrip('/')}/file/download"
    if path:
        return f"{base}?user_id={quote(user_id)}&path={quote(path)}"
    if doc_id:
        return f"{base}?user_id={quote(user_id)}&doc_id={quote(doc_id)}"
    return ""


def linkify_file_urls(text: str, *, user_id: str = "", api_root_url: str = "") -> str:
    raw_text = str(text or "")

    def replace(match: re.Match[str]) -> str:
        raw_url = match.group(1)
        absolute_url = normalize_file_url(raw_url, api_root_url=api_root_url)
        label = "Render" if "/file/render?" in raw_url else "Download"
        return f"[{label}]({absolute_url})"

    linked_text = FILE_ANY_URL_RE.sub(replace, raw_text)

    if not user_id:
        return linked_text

    def replace_workspace_path(match: re.Match[str]) -> str:
        if _looks_like_example_path(raw_text, match.start(1)):
            return match.group(1)
        raw_path = match.group(1).strip()
        render_url = build_file_render_url(api_root_url=api_root_url, user_id=user_id, path=raw_path)
        return f"[{raw_path}]({render_url})"

    return WORKSPACE_FILE_PATH_RE.sub(replace_workspace_path, linked_text)


def derive_download_url(render_url: str, api_root_url: str = "") -> str:
    normalized = normalize_file_url(render_url, api_root_url=api_root_url)
    return normalized.replace("/file/render?", "/file/download?", 1)


def extract_tencent_route_urls(text: str, *, extra: Optional[Dict[str, Any]] = None) -> List[str]:
    urls: List[str] = []
    seen: set[str] = set()

    def add(candidate: str) -> None:
        normalized = str(candidate or "").strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            urls.append(normalized)

    for match in TENCENT_ROUTE_URL_RE.finditer(str(text or "")):
        add(match.group(1))

    payload = extra if isinstance(extra, dict) else {}
    if payload.get("tencent_route_url"):
        add(str(payload.get("tencent_route_url")))

    attachments = payload.get("attachments")
    if isinstance(attachments, list):
        for item in attachments:
            if not isinstance(item, dict):
                continue
            if item.get("tencent_route_url"):
                add(str(item.get("tencent_route_url")))

    return urls


def extract_download_urls(text: str, *, api_root_url: str = "", extra: Optional[Dict[str, Any]] = None) -> List[str]:
    urls: List[str] = []
    seen: set[str] = set()

    def add(candidate: str) -> None:
        normalized = normalize_file_url(candidate, api_root_url=api_root_url)
        if normalized and normalized not in seen:
            seen.add(normalized)
            urls.append(normalized)

    for match in FILE_DOWNLOAD_URL_RE.finditer(str(text or "")):
        add(match.group(1))

    payload = extra if isinstance(extra, dict) else {}
    user_id = str(payload.get("user_id") or "").strip()
    if user_id:
        workspace_dirs: List[str] = []

        def best_workspace_relative_path(raw_path: str) -> str:
            for candidate in reversed(candidate_workspace_relative_paths(raw_path)):
                if not re.match(r"^[A-Za-z]:", candidate):
                    return candidate
            return ""

        def add_workspace_file_path(file_path: str) -> None:
            normalized_path = sanitize_workspace_relative_path(file_path).lstrip("/")
            if is_renderable_file_name(normalized_path):
                add(build_file_download_url(api_root_url=api_root_url, user_id=user_id, path=normalized_path))

        def add_workspace_dir_path(dir_path: str) -> None:
            normalized_dir = sanitize_workspace_relative_path(best_workspace_relative_path(dir_path)).lstrip("/")
            if not normalized_dir or Path(normalized_dir).suffix:
                return
            if not normalized_dir.endswith("/"):
                normalized_dir = f"{normalized_dir}/"
            if normalized_dir not in workspace_dirs:
                workspace_dirs.append(normalized_dir)

        for match in WORKSPACE_FILE_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(1)):
                continue
            file_path = match.group(1).strip()
            add_workspace_file_path(file_path)
        for match in WORKSPACE_DIR_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(1)):
                continue
            add_workspace_dir_path(match.group(1).strip())
        for match in WINDOWS_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(0)):
                continue
            relative_path = best_workspace_relative_path(match.group(0))
            if not relative_path:
                continue
            if is_renderable_file_name(relative_path):
                add_workspace_file_path(relative_path)
            else:
                add_workspace_dir_path(relative_path)
        for match in BARE_RENDERABLE_FILE_RE.finditer(str(text or "")):
            file_name = sanitize_workspace_relative_path(match.group(1))
            if not workspace_dirs or "/" in file_name:
                continue
            for directory in workspace_dirs:
                add_workspace_file_path(f"{directory}{file_name}")

    attachments = payload.get("attachments")
    if isinstance(attachments, list):
        for item in attachments:
            if not isinstance(item, dict):
                continue
            if item.get("download_url"):
                add(str(item.get("download_url")))

    return urls


def extract_render_urls(
    text: str,
    *,
    user_id: str = "",
    api_root_url: str = "",
    extra: Optional[Dict[str, Any]] = None,
) -> List[str]:
    urls: List[str] = []
    seen: set[str] = set()

    def add(candidate: str) -> None:
        normalized = normalize_file_url(candidate, api_root_url=api_root_url)
        if normalized and normalized not in seen:
            seen.add(normalized)
            urls.append(normalized)

    for match in FILE_RENDER_URL_RE.finditer(str(text or "")):
        add(match.group(1))

    if user_id:
        workspace_dirs: List[str] = []

        def best_workspace_relative_path(raw_path: str) -> str:
            for candidate in reversed(candidate_workspace_relative_paths(raw_path)):
                if not re.match(r"^[A-Za-z]:", candidate):
                    return candidate
            return ""

        def add_workspace_file_path(file_path: str) -> None:
            normalized_path = sanitize_workspace_relative_path(file_path).lstrip("/")
            if is_renderable_file_name(normalized_path):
                add(build_file_render_url(api_root_url=api_root_url, user_id=user_id, path=normalized_path))

        def add_workspace_dir_path(dir_path: str) -> None:
            normalized_dir = sanitize_workspace_relative_path(best_workspace_relative_path(dir_path)).lstrip("/")
            if not normalized_dir or Path(normalized_dir).suffix:
                return
            if not normalized_dir.endswith("/"):
                normalized_dir = f"{normalized_dir}/"
            if normalized_dir not in workspace_dirs:
                workspace_dirs.append(normalized_dir)

        for match in WORKSPACE_FILE_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(1)):
                continue
            file_path = match.group(1).strip()
            add_workspace_file_path(file_path)
        for match in WORKSPACE_DIR_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(1)):
                continue
            add_workspace_dir_path(match.group(1).strip())
        for match in WINDOWS_PATH_RE.finditer(str(text or "")):
            if _looks_like_example_path(str(text or ""), match.start(0)):
                continue
            relative_path = best_workspace_relative_path(match.group(0))
            if not relative_path:
                continue
            if is_renderable_file_name(relative_path):
                add_workspace_file_path(relative_path)
            else:
                add_workspace_dir_path(relative_path)
        for match in BARE_RENDERABLE_FILE_RE.finditer(str(text or "")):
            file_name = sanitize_workspace_relative_path(match.group(1))
            if not workspace_dirs or "/" in file_name:
                continue
            for directory in workspace_dirs:
                add_workspace_file_path(f"{directory}{file_name}")

    payload = extra if isinstance(extra, dict) else {}
    attachments = payload.get("attachments")
    if isinstance(attachments, list):
        for item in attachments:
            if not isinstance(item, dict):
                continue
            if item.get("render_url"):
                add(str(item.get("render_url")))
                continue
            attachment_path = str(item.get("path") or "").strip()
            if attachment_path and user_id:
                add(build_file_render_url(api_root_url=api_root_url, user_id=user_id, path=attachment_path))
                continue
            attachment_doc_id = str(item.get("doc_id") or "").strip()
            if attachment_doc_id and user_id:
                add(build_file_render_url(api_root_url=api_root_url, user_id=user_id, doc_id=attachment_doc_id))

    return urls
