"""Bounded session file exchange. Only virtual paths and bytes cross the VM boundary."""

from __future__ import annotations

import base64
import hashlib
import re
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath

from src.agent.sandbox.context import SandboxContext
from src.agent.sandbox.files import WorkspaceFiles, open_file, put_missing


_TOTAL = 32 * 1024 * 1024
_CHUNK = 512 * 1024
_MAX_FILES = 64
_FIELDS = {"type", "relative_path", "size", "offset", "sha256", "data"}
_ARTIFACT_EXCLUDED_ROOTS = frozenset({"attachments", "downloads"})


def _relative(name):
    if not isinstance(name, str) or not name or len(name) > 1024:
        raise ValueError("Invalid session file name")
    parts = name.split("/")
    if (len(parts) > 32 or parts[0] == "deps" or any(
        not part or part.startswith(".") or part.endswith((" ", ".")) or len(part.encode()) > 255
        or not part.isprintable() or re.search(r'[\\:?*"<>|]', part)
        or PureWindowsPath(part).is_reserved()
        for part in parts
    ) or any(p in {"env", "venv", "__pycache__", "node_modules"} for p in parts[:-1])):
        raise ValueError("Invalid session file path")
    return PurePosixPath(*parts).as_posix()


class _Budget:
    def __init__(self, limit):
        self.limit, self.total, self.names = limit, 0, set()

    def add(self, name, size):
        if (type(size) is not int or not 0 <= size <= self.limit or size + self.total > _TOTAL
                or name.casefold() in self.names or len(self.names) >= _MAX_FILES):
            raise ValueError("Session file is duplicated or exceeds transfer limits")
        self.total += size
        self.names.add(name.casefold())


def _send(root, kind, limit, previous):
    exclude_roots = _ARTIFACT_EXCLUDED_ROOTS if kind == "artifact" else ()
    files = WorkspaceFiles.scan(root, limit, exclude_roots=exclude_roots)
    budget = _Budget(limit)
    for relative, digest in sorted(files.items()):
        if previous.get(relative) == digest:
            continue
        name = _relative(relative)
        with open_file(root, name) as stream:
            # Read a bounded stable copy; never follow workspace links.
            content = stream.read(limit + 1)
        budget.add(name, len(content))
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError("Session file changed during transfer")
        yield from _frames(kind, name, content, digest)


def _frames(kind, name, content, digest):
    for offset in range(0, max(len(content), 1), _CHUNK):
        yield {"type": kind, "relative_path": name, "sha256": digest, "size": len(content),
               "offset": offset, "data": base64.b64encode(content[offset:offset + _CHUNK]).decode("ascii")}


class _Receiver:
    def __init__(self, root, kind, limit):
        self.root, self.kind = root, kind
        self.budget = _Budget(limit)
        self.current = None
        self.buffer = bytearray()
        self.complete = {}
        self.sealed = False

    def receive(self, message):
        if (self.sealed or not isinstance(message, dict) or message.keys() != _FIELDS
                or message["type"] != self.kind):
            raise ValueError("Unexpected session file frame")
        name = _relative(message["relative_path"])
        if self.kind == "artifact" and name.split("/")[0].casefold() == "attachments":
            raise ValueError("Reserved session input directory")
        size, offset, digest, data = (message[key] for key in ("size", "offset", "sha256", "data"))
        if (type(offset) is not int or type(size) is not int or offset != len(self.buffer)
                or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)
                or not isinstance(data, str) or len(data) > 4 * ((_CHUNK + 2) // 3)):
            raise ValueError("Invalid session file metadata")
        if self.current is None:
            self.budget.add(name, size)
            self.current = (name, size, digest)
        if self.current != (name, size, digest):
            raise ValueError("Interleaved session files")
        block = base64.b64decode(data, validate=True)
        if len(block) != min(_CHUNK, size - offset):
            raise ValueError("Invalid session file block")
        self.buffer.extend(block)
        if len(self.buffer) == size:
            if hashlib.sha256(self.buffer).hexdigest() != digest:
                raise ValueError("Session file checksum mismatch")
            put_missing(self.root, name, self.buffer)
            self.complete[name] = digest
            self.buffer.clear()
            self.current = None

    def finish(self):
        if self.current is not None:
            raise ValueError("Incomplete session file")
        self.sealed = True


class PlatformFiles:
    """Stage on the platform only. Caller commits after both done and released."""

    def __init__(self, user_id: str, session_id: str, run_id: str):
        from src.agent.sandbox import sandbox_service
        from src.agent.tools.workspace_paths import get_workspace_base_path, normalize_user_id

        if not all(isinstance(v, str) and v.strip() for v in (user_id, session_id, run_id)):
            raise ValueError("A user, session and run are required")
        base = get_workspace_base_path()
        if base is None:
            raise ValueError("The VM file service requires a configured workspace")
        owner = base / normalize_user_id(user_id)
        if owner.is_symlink() or owner.is_junction() or owner.resolve().parent != base:
            raise ValueError("Invalid user workspace")
        owner.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.context = SandboxContext(user_id, session_id, run_id=run_id)
        self.attachment_sources = {}
        self.files = WorkspaceFiles(sandbox_service.execution_queue())
        self.limit = min(_TOTAL, sandbox_service.settings().max_file_mb * 1024**2)

    def __enter__(self):
        self.stage = tempfile.TemporaryDirectory(prefix="vm-io-", dir=self.files.queue.path.parent)
        try:
            root = Path(self.stage.name)
            self.source = root / "inputs"
            self.source.mkdir()
            self.receiver = _Receiver(root / "outputs", "artifact", self.limit)
            self.receiver.root.mkdir()
            return self
        except BaseException:
            self.stage.cleanup()
            raise

    def inputs(self):
        from .attachments import stage

        self.attachment_sources = stage(self.context, self.source, self.limit)
        self.files.prepare(self.context, self.source, self.limit, include_attachments=False)
        yield from _send(self.source, "input", self.limit, {})

    def receive(self, message):
        self.receiver.receive(message)

    def commit(self):
        self.receiver.finish()
        if WorkspaceFiles.scan(self.receiver.root, self.limit) != self.receiver.complete:
            raise ValueError("Inconsistent session artifact manifest")
        return self.files.collect(self.context, self.receiver.root, {}, self.context.run_id, self.limit)

    def __exit__(self, *exc):
        self.stage.cleanup()


class GuestFiles:
    """Worker side only. A pre-existing session file wins over a restored copy."""

    def __init__(self, root: Path, artifact_limit=_TOTAL):
        self.root = Path(root)
        self.receiver = _Receiver(self.root, "input", _TOTAL)
        self.before = None
        self.artifact_limit = min(_TOTAL, artifact_limit)
        self.presented = None

    def __enter__(self):
        if self.root.is_symlink() or self.root.is_junction() or not self.root.is_dir():
            raise ValueError("Invalid session root")
        return self

    def receive(self, message):
        self.receiver.receive(message)

    def snapshot(self):
        self.receiver.finish()
        self.before = WorkspaceFiles.scan(self.root, self.artifact_limit, exclude_roots=_ARTIFACT_EXCLUDED_ROOTS)

    @property
    def paths(self):
        return sorted(self.receiver.complete)

    def present(self, paths):
        """Select stable copies now, using the same limits as the receiver."""
        if self.before is None:
            raise ValueError("Session snapshot required")
        budget = _Budget(self.artifact_limit)
        selected = {}
        for path in paths:
            name = _relative(path)
            if name.split("/", 1)[0].casefold() in _ARTIFACT_EXCLUDED_ROOTS:
                raise ValueError("Copy the deliverable to outputs/ before presenting it")
            with open_file(self.root, name) as stream:
                content = stream.read(min(self.artifact_limit, _TOTAL - budget.total) + 1)
            budget.add(name, len(content))
            selected[name] = content
        self.presented = selected

    def outputs(self):
        if self.before is None:
            raise ValueError("Session snapshot required")
        if self.presented is None:
            yield from _send(self.root, "artifact", self.artifact_limit, self.before)
        else:
            for name, content in self.presented.items():
                yield from _frames("artifact", name, content, hashlib.sha256(content).hexdigest())

    def __exit__(self, *exc):
        self.receiver.buffer.clear()
