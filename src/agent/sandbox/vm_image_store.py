"""Private, byte-preserving storage for offline VM image archives."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from pathlib import Path

from .image_archive import inspect_archive


_ID = re.compile(r"[0-9a-f]{64}")
_MAX_METADATA = 16 * 1024 ** 2


def _filename(name):
    name = name.replace("\\", "/").rsplit("/", 1)[-1] if isinstance(name, str) else ""
    suffix = next((ext for ext in (".tar.gz", ".tgz", ".tar") if name.lower().endswith(ext)), None)
    if not suffix:
        raise ValueError("Upload a docker save .tar/.tar.gz/.tgz archive")
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "-", name[:-len(suffix)])[:128].strip("._-")
    return (stem or "image") + suffix


@contextmanager
def _storage_errors():
    try:
        yield
    except (OSError, RecursionError) as exc:
        raise ValueError("Cannot access the VM image archive or its storage") from exc


def _check_directory(path):
    if path.is_symlink() or path.is_junction() or not path.is_dir():
        raise ValueError("VM image storage requires a private directory without links")


def _regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("VM image storage requires regular files without links")
    return info.st_size


class VmImageStore:
    def __init__(self, directory: Path):
        self.directory = directory / "vm-images"
        with _storage_errors():
            _check_directory(directory)
            self.directory.mkdir(mode=0o700, exist_ok=True)
            _check_directory(self.directory)
            if os.name != "nt":
                self.directory.chmod(0o700)

    def _path(self, archive_id):
        if not isinstance(archive_id, str) or not _ID.fullmatch(archive_id):
            raise ValueError("Invalid VM image archive ID")
        _check_directory(self.directory.parent)
        _check_directory(self.directory)
        path = self.directory / archive_id
        if not path.exists():
            raise ValueError("VM image archive not found")
        _check_directory(path)
        return path

    def _read(self, archive_id):
        path = self._path(archive_id)
        meta = path / "metadata.json"
        size = _regular(path / "archive")
        if _regular(meta) > _MAX_METADATA:
            raise ValueError("VM image metadata exceeds 16 MiB")
        item = json.loads(meta.read_bytes())
        if (not isinstance(item, dict)
                or item.keys() - {"source"} != {"id", "size", "filename", "tags", "image_ids", "created_at"}
                or item.get("source", "upload") not in ("upload", "snapshot")
                or item["id"] != archive_id or item["size"] != size
                or not isinstance(item["created_at"], str)
                or not isinstance(item["tags"], list) or not isinstance(item["image_ids"], list)
                or _filename(item["filename"]) != item["filename"]):
            raise ValueError("Invalid VM image archive metadata")
        return item

    def images(self):
        with _storage_errors():
            _check_directory(self.directory.parent)
            _check_directory(self.directory)
            items = [self._read(path.name) for path in self.directory.iterdir() if _ID.fullmatch(path.name)]
            return sorted(items, key=lambda item: item["created_at"], reverse=True)

    def upload(self, stream, filename, *, source="upload"):
        filename = _filename(filename)
        limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
        with _storage_errors():
            _check_directory(self.directory.parent)
            _check_directory(self.directory)
            with tempfile.TemporaryDirectory(prefix=".upload-", dir=self.directory) as staging:
                folder = Path(staging)
                digest = hashlib.sha256()
                stream.seek(0)
                with (folder / "archive").open("x+b") as output:
                    if os.name != "nt":
                        os.fchmod(output.fileno(), 0o600)
                    while chunk := stream.read(1024 ** 2):
                        if output.tell() + len(chunk) > limit:
                            raise ValueError("Image archive exceeds the upload size limit")
                        output.write(chunk)
                        digest.update(chunk)
                    size = output.tell()
                    output.seek(0)
                    entries = inspect_archive(output)
                archive_id = digest.hexdigest()
                item = {
                    "id": archive_id, "filename": filename, "size": size,
                    "tags": list(dict.fromkeys(tag for entry in entries for tag in entry["tags"])),
                    "image_ids": [entry["id"] for entry in entries],
                    "created_at": datetime.now(UTC).isoformat(),
                }
                if source == "snapshot":
                    item["source"] = source
                with (folder / "metadata.json").open("x", encoding="utf-8") as meta:
                    if os.name != "nt":
                        os.fchmod(meta.fileno(), 0o600)
                    json.dump(item, meta, separators=(",", ":"))
                    if meta.tell() > _MAX_METADATA:
                        raise ValueError("VM image metadata exceeds 16 MiB")
                # A directory rename publishes both files together. A previous
                # upload, even from another process, owns its non-empty directory.
                target = self.directory / archive_id
                try:
                    folder.rename(target)
                except OSError:
                    if not target.exists():
                        raise
                    with self._verified(archive_id) as (existing, _):
                        return existing
                return item

    @contextmanager
    def _verified(self, archive_id):
        with ExitStack() as stack:
            with _storage_errors():
                item = self._read(archive_id)
                stream = stack.enter_context((self.directory / archive_id / "archive").open("rb"))
                if hashlib.file_digest(stream, "sha256").hexdigest() != archive_id:
                    raise ValueError("VM image archive checksum mismatch")
                stream.seek(0)
            yield item, stream

    @contextmanager
    def export(self, archive_id):
        with self._verified(archive_id) as (item, stream):
            yield item["filename"], stream

    def delete(self, archive_id):
        with _storage_errors():
            path = self._path(archive_id)
            _regular(path / "metadata.json")
            _regular(path / "archive")
            with tempfile.TemporaryDirectory(prefix=".delete-", dir=self.directory) as staging:
                path.rename(Path(staging) / archive_id)
