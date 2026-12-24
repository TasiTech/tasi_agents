"""Bounded, read-only inspection of the current guest workspace."""
from contextlib import ExitStack, contextmanager
from fnmatch import fnmatchcase
from io import BytesIO
import json
import os
from pathlib import Path
import re
import time
from zipfile import ZipFile

from src.agent.sandbox.files import _parts, open_file
from src.agent.tools.base_tool import BaseTool, ToolResult
from src.agent.tools.workspace_paths import guest_workspace_path

_IGNORED = {"node_modules", "__pycache__", "venv"}
_TEXT_SUFFIXES = {".txt", ".md", ".csv", ".tsv", ".json", ".jsonl", ".yaml", ".yml", ".log", ".xml", ".html", ".svg"}
_MAX_FILE = 16 * 1024 * 1024


def _relative(root, path, *, allow_skills=False):
    candidate = guest_workspace_path(Path(path).expanduser(), root)
    if candidate.is_absolute():
        candidate = candidate.relative_to(root)
    relative = candidate.as_posix()
    if allow_skills and candidate.parts[:1] == (".skills",):
        if len(candidate.parts) > 1:
            _parts(candidate.relative_to(".skills").as_posix())
    elif relative != ".":
        _parts(relative)
    return relative


class PresentFilesTool(BaseTool):
    name = "present_files"
    description = (
        "Select the final files under this session workspace for preview and download in chat. "
        "Pass all deliverables together, after completing edits. The latest selection supersedes previous selections."
    )
    parameters = {"type": "object", "properties": {
        "paths": {"type": "array", "items": {"type": "string"}, "minItems": 1, "maxItems": 64},
    }, "required": ["paths"], "additionalProperties": False}

    async def execute(self, paths, **kwargs):
        from . import bridge

        files = getattr(bridge.channel, "files", None)
        if files is None:
            return ToolResult(success=False, error="File delivery requires the current sandbox session")
        if (not isinstance(paths, list) or not 1 <= len(paths) <= 64
                or any(not isinstance(path, str) or not path.strip() for path in paths)):
            return ToolResult(success=False, error="Provide valid paths to the files to present")
        try:
            relative = [_relative(files.root, path) for path in paths]
            files.present(relative)
        except ValueError as exc:
            return ToolResult(success=False, error=str(exc))
        except OSError:
            return ToolResult(success=False, error="A selected file is unavailable in the current workspace")
        return ToolResult(success=True, content="Selected for delivery when the task completes:\n"
                          + "\n".join(f"- {name}" for name in relative))


@contextmanager
def _directory(path, parent=None):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


class _SearchLimit(Exception):
    pass


class SearchFilesTool(BaseTool):
    name = "search_files"
    description = "Find files by name (glob or regex), or search UTF-8 text with a literal or regex. Workspace paths and line numbers are returned with bounded snippets."
    parameters = {"type": "object", "required": ["query"], "properties": {
        "query": {"type": "string", "maxLength": 256},
        "path": {"type": "string", "default": "."},
        "mode": {"type": "string", "enum": ["name", "content"], "default": "name"},
        "regex": {"type": "boolean", "default": False},
        "case_sensitive": {"type": "boolean", "default": False},
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 25},
    }}

    def __init__(self, root):
        self.root = root

    async def execute(self, query, path=".", mode="name", regex=False, case_sensitive=False, limit=25, **kwargs):
        import regex as regex_module

        if (not isinstance(query, str) or not 1 <= len(query) <= 256 or mode not in ("name", "content")
                or type(limit) is not int or not 1 <= limit <= 50):
            return ToolResult(success=False, error="Invalid search query, mode, or result limit")
        try:
            pattern = regex_module.compile(query, 0 if case_sensitive else regex_module.IGNORECASE) if regex else None
            folder = _relative(self.root, path, allow_skills=True)
        except (ValueError, TypeError, regex_module.error):
            return ToolResult(success=False, error="Invalid workspace path or regular expression")

        results = []
        entries = bytes_read = 0
        truncated = False
        deadline = time.monotonic() + 3

        def check_budget():
            if entries >= 4000 or time.monotonic() > deadline or len(results) >= limit:
                raise _SearchLimit

        def find(value):
            if pattern is not None:
                return pattern.search(value, timeout=0.025) is not None
            needle = query if case_sensitive else query.casefold()
            haystack = value if case_sensitive else value.casefold()
            if mode == "name" and any(mark in needle for mark in "*?["):
                return fnmatchcase(haystack, needle)
            return needle in haystack

        def search_content(relative):
            nonlocal bytes_read, truncated
            remaining = 8 * 1024 * 1024 - bytes_read
            if remaining <= 0:
                raise _SearchLimit
            cap = min(remaining, 256 * 1024)
            try:
                if relative.startswith(".skills/"):
                    stream_file = open_file(self.root / ".skills", relative.removeprefix(".skills/"))
                else:
                    stream_file = open_file(self.root, relative)
                with stream_file as stream:
                    data = stream.read(cap + 1)
            except (OSError, ValueError):
                return
            bytes_read += len(data)
            if b"\0" in data:
                return
            partial = len(data) > cap
            if partial:
                truncated = True
                data = data[:cap].rpartition(b"\n")[0]
            try:
                lines = data.decode("utf-8").splitlines()
            except UnicodeDecodeError:
                return
            for number, line in enumerate(lines, 1):
                check_budget()
                if len(line) > 8192:
                    truncated = True
                    line = line[:8192]
                if find(line):
                    results.append({"path": relative, "line": number, "text": line[:240]})

        def walk(directory, prefix, depth):
            nonlocal entries, truncated
            with os.scandir(directory) as items:
                for item in items:
                    check_budget()
                    entries += 1
                    if item.name.startswith(".") or item.name in _IGNORED:
                        continue
                    relative = f"{prefix}/{item.name}" if prefix else item.name
                    if len(relative.encode("utf-8", errors="replace")) > 768:
                        truncated = True
                        continue
                    try:
                        if item.is_dir(follow_symlinks=False):
                            if depth == 8:
                                truncated = True
                                continue
                            with _directory(item.name, directory) as child:
                                walk(child, relative, depth + 1)
                        elif item.is_file(follow_symlinks=False) and item.stat(follow_symlinks=False).st_nlink == 1:
                            if mode == "content":
                                search_content(relative)
                            elif find(item.name):
                                results.append({"path": relative})
                    except OSError:
                        truncated = True

        try:
            with ExitStack() as stack:
                fd = stack.enter_context(_directory(self.root))
                if folder != ".":
                    for part in Path(folder).parts:
                        fd = stack.enter_context(_directory(part, fd))
                walk(fd, "" if folder == "." else folder, 0)
        except TimeoutError:
            return ToolResult(success=False, timed_out=True, error="Regular expression exceeded the search time limit")
        except _SearchLimit:
            truncated = True
        except OSError:
            return ToolResult(success=False, error="Workspace directory is unavailable")
        return ToolResult(success=True, content=json.dumps(
            {"matches": results, "truncated": truncated}, ensure_ascii=True))


def _office_summary(data, suffix):
    from defusedxml.ElementTree import fromstring

    with ZipFile(BytesIO(data)) as archive:
        members = archive.infolist()
        if (len(members) > 2048 or sum(item.file_size for item in members) > 48 * 1024 * 1024
                or len({item.filename for item in members}) != len(members)):
            raise ValueError("Office archive exceeds the inspection limit")

        def xml(name):
            info = archive.getinfo(name)
            if info.file_size > 4 * 1024 * 1024:
                raise ValueError("Office XML exceeds the inspection limit")
            return fromstring(archive.read(info), forbid_dtd=True)

        if not xml("[Content_Types].xml").tag.endswith("}Types"):
            raise ValueError("Invalid Office content types")
        if suffix == ".docx":
            body = xml("word/document.xml").find("{*}body")
            if body is None:
                raise ValueError("Missing Word document body")
            return {"paragraphs": len(body.findall("{*}p")), "tables": len(body.findall("{*}tbl"))}
        if suffix == ".pptx":
            deck = xml("ppt/presentation.xml")
            if not deck.tag.endswith("}presentation"):
                raise ValueError("Invalid PowerPoint presentation")
            return {"slides": len(deck.findall("{*}sldIdLst/{*}sldId"))}
        book = xml("xl/workbook.xml")
        if not book.tag.endswith("}workbook"):
            raise ValueError("Invalid Excel workbook")
        sheets = book.findall("{*}sheets/{*}sheet")
        parts = [item for item in members if re.fullmatch(r"xl/worksheets/sheet[0-9]+\.xml", item.filename)]
        sample = [item for item in parts[:12] if item.file_size <= 1024 * 1024]
        formulas = sum(1 for item in sample for _ in xml(item.filename).iterfind(".//{*}c/{*}f"))
        partial = len(sample) < len(parts)
        return {"sheets": [s.get("name", "")[:80] for s in sheets[:50]], "sheet_count": len(sheets),
                "formulas_in_sample" if partial else "formulas": formulas, "truncated": partial or len(sheets) > 50}


class InspectArtifactTool(BaseTool):
    name = "inspect_artifact"
    description = "Inspect a generated PDF, DOCX, PPTX, XLSX or UTF-8 text artifact in the workspace. Return file size and basic structure without executing or modifying the document."
    parameters = {"type": "object", "required": ["path"], "properties": {"path": {"type": "string"}}}

    def __init__(self, root):
        self.root = root

    async def execute(self, path, **kwargs):
        try:
            relative = _relative(self.root, path)
            suffix = Path(relative).suffix.lower()
            if suffix not in _TEXT_SUFFIXES | {".pdf", ".docx", ".pptx", ".xlsx"}:
                return ToolResult(success=False, error="Unsupported artifact type")
            with open_file(self.root, relative) as stream:
                limit = 256 * 1024 if suffix in _TEXT_SUFFIXES else _MAX_FILE
                size = os.fstat(stream.fileno()).st_size
                data = stream.read(limit + 1)
            info = {"path": relative, "format": suffix[1:], "size_bytes": size}
            if suffix in _TEXT_SUFFIXES:
                partial = len(data) > limit
                text = data[:limit].decode("utf-8", errors="replace" if partial else "strict")
                if "\0" in text:
                    raise ValueError("Binary text artifact")
                info.update(sample_lines=len(text.splitlines()), preview=text[:2000], truncated=partial or len(text) > 2000)
            elif len(data) > limit:
                return ToolResult(success=False, error="Artifact exceeds the 16 MiB inspection limit")
            elif suffix == ".pdf":
                from pypdf import PdfReader

                if not data.startswith(b"%PDF-"):
                    raise ValueError("Missing PDF header")
                reader = PdfReader(BytesIO(data), strict=True)
                if reader.is_encrypted:
                    return ToolResult(success=False, error="Encrypted PDFs cannot be inspected")
                info["pages"] = len(reader.pages)
            else:
                info.update(_office_summary(data, suffix))
            return ToolResult(success=True, content=json.dumps(info, ensure_ascii=True))
        except Exception:
            return ToolResult(success=False, error="Artifact is unavailable, malformed, or exceeds the inspection limits")
