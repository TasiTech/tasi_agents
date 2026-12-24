"""Attachment staging and immutable execution artifacts, outside the sandbox.

Only bounded regular files are transferred. POSIX directory-descriptor walks
prevent sandbox symlinks from turning a transfer into a host read or write.
"""
import hashlib
import json
import mimetypes
import os
from pathlib import Path, PurePosixPath
import re
import stat
from urllib.parse import urlencode


def safe_name(value: str) -> str:
    name = re.sub(r"[\\/:\x00-\x1f]", "_", value).strip(". ")[:160]
    return name or "file"


def attachment_path(doc_id: str, filename: str) -> str:
    return f"attachments/{hashlib.sha256(doc_id.encode()).hexdigest()[:16]}/{safe_name(filename)}"


def _parts(relative: str):
    path = PurePosixPath(relative.replace("\\", "/"))
    if path.is_absolute() or not path.parts or any(p in {".", ".."} or p.startswith(".") or ":" in p for p in path.parts):
        raise ValueError("Invalid sandbox transfer path")
    return path.parts


def _windows_open(root: Path, parts, write):
    import ctypes
    from ctypes import wintypes
    import msvcrt
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                                  wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.GetFinalPathNameByHandleW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
    locked = []
    invalid = ctypes.c_void_p(-1).value
    def open_handle(path, *, directory=False):
        handle = kernel.CreateFileW(str(path), 0x80000000 if directory or not write else 0x40000000,
                                    3, None, 1 if write and not directory else 3,
                                    0x00200000 | (0x02000000 if directory else 0), None)
        if handle == invalid:
            error = ctypes.get_last_error()
            if error in (80, 183):
                raise FileExistsError(str(path))
            raise ctypes.WinError(error)
        # OPEN_REPARSE_POINT and sharing without DELETE hold every traversed
        # directory in place until the final file handle has been acquired.
        if path.is_symlink() or path.is_junction():
            kernel.CloseHandle(handle)
            raise ValueError("Sandbox transfer cannot follow links")
        return handle
    try:
        parent = root
        locked.append(open_handle(parent, directory=True))
        for part in parts[:-1]:
            parent = parent / part
            if write:
                parent.mkdir(exist_ok=True)
            locked.append(open_handle(parent, directory=True))
        handle = open_handle(parent / parts[-1])
        try:
            buffer = ctypes.create_unicode_buffer(32768)
            length = kernel.GetFinalPathNameByHandleW(handle, buffer, len(buffer), 0)
            if not length or length >= len(buffer):
                raise ValueError("Could not verify sandbox file handle")
            Path(buffer.value.removeprefix("\\\\?\\")).resolve().relative_to(root.resolve())
            descriptor = msvcrt.open_osfhandle(handle, os.O_BINARY | (os.O_WRONLY if write else os.O_RDONLY))
        except Exception:
            kernel.CloseHandle(handle)
            raise
        return descriptor
    finally:
        for handle in reversed(locked):
            kernel.CloseHandle(handle)


def open_file(root: Path, relative: str, *, write=False, owner_uid=None):
    parts = _parts(relative)
    if os.name != "nt":
        descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for part in parts[:-1]:
                if write:
                    try:
                        os.mkdir(part, mode=0o755, dir_fd=descriptor)
                        if owner_uid is not None:
                            os.chown(part, owner_uid, owner_uid, dir_fd=descriptor, follow_symlinks=False)
                    except FileExistsError:
                        pass
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = child
            flags = os.O_NOFOLLOW | os.O_NONBLOCK | (os.O_WRONLY | os.O_CREAT | os.O_EXCL if write else os.O_RDONLY)
            fd = os.open(parts[-1], flags, 0o644, dir_fd=descriptor)
        finally:
            os.close(descriptor)
    else:
        fd = _windows_open(root, parts, write)
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        os.close(fd)
        raise ValueError("Sandbox transfers require regular files without hard links")
    return os.fdopen(fd, "wb" if write else "rb")


def put_missing(root: Path, relative: str, content: bytes, owner_uid=None):
    try:
        with open_file(root, relative, write=True, owner_uid=owner_uid) as stream:
            stream.write(content)
            if owner_uid is not None:
                os.fchown(stream.fileno(), owner_uid, owner_uid)
    except FileExistsError:
        # Verify an existing name too; never silently accept a planted symlink.
        with open_file(root, relative):
            pass


def existing_size(root, relative):
    try:
        with open_file(root, relative) as stream:
            return os.fstat(stream.fileno()).st_size
    except FileNotFoundError:
        return None


def session_documents(user_id: str, session_id: str):
    if not session_id:
        return []
    from src.common.history import load_history_records
    documents = {}
    for record in load_history_records(user_id=user_id, session_id=session_id, limit=None):
        extra = record.get("extra") or {}
        for item in extra.get("attachments", []):
            if isinstance(item, dict) and item.get("doc_id"):
                documents[str(item["doc_id"])] = str(item.get("filename") or "file")
        for doc_id in extra.get("doc_ids", []):
            documents.setdefault(str(doc_id), "file")
    return list(documents.items())[-64:]


class WorkspaceFiles:
    def __init__(self, queue):
        self.queue = queue
        with queue.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS artifacts (
                id TEXT PRIMARY KEY,user_id TEXT NOT NULL,session_id TEXT NOT NULL,
                relative_path TEXT NOT NULL,metadata TEXT NOT NULL,created REAL NOT NULL)""")

    def list(self, user_id, session_id):
        with self.queue.connect() as db:
            rows = db.execute("SELECT metadata FROM artifacts WHERE user_id=? AND session_id=? ORDER BY created,id", (user_id, session_id)).fetchall()
        return [json.loads(row[0]) for row in rows]

    def prepare(self, context, root: Path, limit: int, owner_uid=None, *, include_attachments=True):
        if context is None or not context.session_id:
            return
        from src.common.session_documents import _coerce_doc_info
        from src.common.data_base import database_client
        total = 0
        documents = session_documents(context.user_id, context.session_id) if include_attachments else ()
        for doc_id, filename in documents:
            raw = database_client.hget(f"documents_{context.user_id}", doc_id)
            if not raw:
                raise FileNotFoundError(f"Attachment {doc_id} is no longer available; upload it again")
            info = _coerce_doc_info(raw)
            if int(info.get("size") or 0) > limit:
                raise ValueError(f"Attachment exceeds sandbox file limit: {filename}")
            relative = attachment_path(doc_id, str(info.get("doc_name") or filename))
            staged_size = existing_size(root, relative)
            if staged_size is not None:
                total += staged_size
                if staged_size > limit or total > 4 * limit:
                    raise ValueError("Session attachments exceed sandbox import limit")
                continue
            if info.get("doc_store_mode", "local") == "local":
                with Path(info["doc_location"]).open("rb") as stream:
                    content = stream.read(limit + 1)
            elif info.get("doc_store_mode") == "s3":
                from src.common.s3 import S3Conn
                bucket, _, key = info["doc_location"].partition("/")
                response = S3Conn().conn.get_object(Bucket=bucket, Key=key)
                try:
                    content = response["Body"].read(limit + 1)
                finally:
                    response["Body"].close()
            else:
                raise ValueError("Unsupported attachment storage")
            if len(content) > limit:
                raise ValueError(f"Attachment exceeds sandbox file limit: {filename}")
            total += len(content)
            if total > 4 * limit:
                raise ValueError("Session attachments exceed sandbox import limit")
            put_missing(root, relative, content, owner_uid)
        # New temporary workspaces restore the latest version of each output.
        latest = {item["relative_path"]: item for item in self.list(context.user_id, context.session_id)}
        from src.agent.tools.workspace_paths import get_user_workspace_root
        owner_root = get_user_workspace_root(context.user_id)
        for item in latest.values():
            if not include_attachments and _parts(item["relative_path"])[0].casefold() == "attachments":
                continue
            staged_size = existing_size(root, item["relative_path"])
            if staged_size is not None:
                continue
            with open_file(owner_root, item["path"]) as stream:
                content = stream.read(limit + 1)
            total += len(content)
            if len(content) > limit or total > 4 * limit:
                raise ValueError("Session artifacts exceed sandbox import limit")
            put_missing(root, item["relative_path"], content, owner_uid)

    @staticmethod
    def scan(root: Path, limit: int, *, exclude_roots=()):
        result = {}
        total = 0
        entries = 0
        directories = [root]
        visited = 0
        while directories:
            directory = directories.pop()
            visited += 1
            if visited > 512:
                raise ValueError("Workspace contains too many directories to collect artifacts")
            with os.scandir(directory) as children:
                for entry in children:
                    if directory == root and entry.name.casefold() in exclude_roots:
                        continue
                    entries += 1
                    if entries > 4096:
                        raise ValueError("Workspace exceeds artifact entry limit")
                    path = Path(entry.path)
                    if entry.name.startswith(".") or entry.is_symlink() or path.is_junction():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        if entry.name not in {"node_modules", "venv", "env", "__pycache__"} and path != root / "deps":
                            directories.append(path)
                        continue
                    relative = path.relative_to(root).as_posix()
                    if len(result) >= 256:
                        raise ValueError("Workspace exceeds artifact file count limit")
                    try:
                        with open_file(root, relative) as stream:
                            info = os.fstat(stream.fileno())
                            if info.st_size > limit:
                                result[relative] = f"oversized:{info.st_size}:{info.st_mtime_ns}"
                                continue
                            total += info.st_size
                            if total > 4 * limit:
                                raise ValueError("Workspace exceeds artifact collection limit")
                            content = stream.read(limit + 1)
                            if len(content) > limit:
                                raise ValueError("File grew beyond artifact transfer limit")
                        result[relative] = hashlib.sha256(content).hexdigest()
                    except (OSError, ValueError) as exc:
                        if isinstance(exc, ValueError) and "limit" in str(exc):
                            raise
                        continue  # Symlinks, FIFOs and other untransferable entries.
        return result

    def collect(self, context, root, before, job_id, limit):
        if context is None or not context.session_id:
            return []
        import time
        from src.agent.tools.workspace_paths import get_user_workspace_root
        owner_root = get_user_workspace_root(context.user_id)
        output_root = owner_root / "sandbox-artifacts"
        if output_root.is_symlink() or output_root.is_junction():
            raise ValueError("Artifact storage cannot be a link")
        output_root.mkdir(exist_ok=True)
        outputs = []
        for relative, digest in self.scan(root, limit).items():
            if before.get(relative) == digest:
                continue
            if digest.startswith("oversized:"):
                raise ValueError(f"Generated file exceeds sandbox transfer limit: {relative}")
            with open_file(root, relative) as stream:
                content = stream.read(limit + 1)
            if len(content) > limit:
                continue
            digest = hashlib.sha256(content).hexdigest()
            artifact_id = hashlib.sha256(f"{job_id}:{relative}:{digest}".encode()).hexdigest()
            path = f"sandbox-artifacts/{artifact_id}/{safe_name(PurePosixPath(relative).name)}"
            put_missing(owner_root, path, content)
            query = urlencode({"user_id": context.user_id, "path": path})
            metadata = {"id": artifact_id, "job_id": job_id, "filename": PurePosixPath(relative).name,
                        "relative_path": relative, "workspace_path": "/workspace/" + relative, "path": path,
                        "size_bytes": len(content), "sha256": digest,
                        "mime_type": mimetypes.guess_type(relative)[0] or "application/octet-stream",
                        "download_url": "/file/download?" + query, "render_url": "/file/render?" + query}
            with self.queue.connect() as db:
                db.execute("INSERT OR IGNORE INTO artifacts VALUES(?,?,?,?,?,?)",
                           (artifact_id, context.user_id, context.session_id, relative, json.dumps(metadata), time.time()))
            outputs.append(metadata)
        return outputs


def artifact_text(result: dict) -> str:
    files = result.get("artifacts") or []
    if not files:
        return ""
    def line(item):
        title = re.sub(r"([\\\[\]])", r"\\\1", item["filename"])
        return f"- [{title}]({item['download_url']}) (workspace: {item['workspace_path']})"
    return "\n\nGenerated files:\n" + "\n".join(line(item) for item in files)
