"""Repack Docker save archives without forwarding host-facing tags or extra metadata."""

import gzip
import hashlib
import io
import json
import os
import re
import tarfile
import tempfile
import zlib
from contextlib import ExitStack, contextmanager
from typing import BinaryIO, Dict, List, Optional


# Python 3.6 and 3.7 report invalid gzip headers as OSError.
_BadGzipFile = getattr(gzip, "BadGzipFile", OSError)


class _ImageMember(tarfile.TarInfo):
    @classmethod
    def frombuf(cls, buf, encoding, errors):
        member = super().frombuf(buf, encoding, errors)
        # tarfile reads extended headers in one allocation before yielding a member.
        if member.size < 0 or (not member.isfile() and member.size > 64 * 1024):
            raise ValueError("Invalid image archive header size")
        return member


def _path(name: str) -> str:
    if not isinstance(name, str) or len(name) > 1024:
        raise ValueError("Invalid image archive path")
    # The standalone release builder also runs this validator on Python 3.6.
    if name.startswith("./"):
        name = name[2:]
    if (not re.fullmatch(r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*", name)
            or any(part in {".", ".."} for part in name.split("/"))):
        raise ValueError("Invalid image archive path")
    return name


def _members(source: tarfile.TarFile, limit: int) -> Dict[str, tarfile.TarInfo]:
    files = {}
    for index, member in enumerate(source):
        if index >= 16384 or member.size < 0 or member.offset_data + member.size > limit:
            raise ValueError("Image archive exceeds the size or file count limit")
        if member.isdir() and member.name == ".":
            continue
        path = _path(member.name)
        if path in files:
            raise ValueError("Duplicate path in image archive")
        if not (member.isdir() or member.isfile()) or member.issparse():
            raise ValueError("Image archives may contain only regular files and directories")
        files[path] = member
    return files


def _file(files: Dict[str, tarfile.TarInfo], name: str) -> tarfile.TarInfo:
    member = files.get(_path(name))
    if not member or not member.isfile():
        raise ValueError("Expected a docker save archive containing manifest.json, image config and layers")
    return member


def _metadata(source: tarfile.TarFile, member: tarfile.TarInfo) -> bytes:
    if member.size > 16 * 1024 * 1024:
        raise ValueError("Image metadata exceeds 16 MiB")
    with source.extractfile(member) as stream:
        return stream.read()


def _tags(value: Optional[List[str]]) -> List[str]:
    if value is None:
        return []
    if not isinstance(value, list) or len(value) > 1024:
        raise ValueError("Invalid image tags")
    for tag in value:
        if not isinstance(tag, str) or not re.fullmatch(r"[A-Za-z0-9._:/\[\]-]{1,512}", tag):
            raise ValueError("Invalid image tag")
    return list(dict.fromkeys(value))


def _write(target: tarfile.TarFile, name: str, data: BinaryIO, size: int) -> None:
    info = tarfile.TarInfo(name)
    info.size = size
    target.addfile(info, data)


def _process_archive(source, target, namespace, export_tags, limit, runtime_base=False):
    files = _members(source, limit)
    manifest = json.loads(_metadata(source, _file(files, "manifest.json")))
    if not isinstance(manifest, list) or not 1 <= len(manifest) <= 128:
        raise ValueError("Expected a docker save archive with 1 to 128 images")

    entries = {}
    rewritten = {}
    layers = {}
    for item in manifest:
        if not isinstance(item, dict) or not isinstance(item.get("Layers"), list):
            raise ValueError("Invalid Docker image manifest")
        config = _metadata(source, _file(files, item.get("Config")))
        digest = hashlib.sha256(config).hexdigest()
        image_id = "sha256:" + digest
        if export_tags is not None and image_id not in export_tags:
            raise ValueError("Docker returned an unexpected image for export")
        parsed = json.loads(config)
        if not isinstance(parsed, dict) or parsed.get("os") != "linux":
            raise ValueError("Only Linux sandbox images are supported")
        rootfs = parsed.get("rootfs")
        hashes = rootfs.get("diff_ids") if isinstance(rootfs, dict) else None
        if not isinstance(hashes, list) or len(hashes) != len(item["Layers"]) or len(hashes) > 256:
            raise ValueError("Image config does not match the layer list")
        if runtime_base:
            # Retain the Linux filesystem only. Do not inherit build triggers,
            # startup commands, environment, labels, health checks or volumes.
            if (not hashes or parsed.get("architecture") not in ("amd64", "arm64")
                    or not all(isinstance(h, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", h)
                               for h in hashes)):
                raise ValueError("Unsupported sandbox image filesystem")
            config = json.dumps({
                "os": "linux", "architecture": parsed["architecture"],
                "config": {"Labels": {"io.tasi.base-source": digest}},
                "rootfs": {"type": "layers", "diff_ids": hashes},
                "history": [{"created_by": "TASI sandbox import"} for _ in hashes],
            }, separators=(",", ":")).encode()
            digest = hashlib.sha256(config).hexdigest()
            image_id = "sha256:" + digest

        # Generate every output path. Only the manifest references determine which
        # layers are copied, and layers shared by multiple images are written once.
        names = []
        for name in item["Layers"]:
            member = _file(files, name)
            if member.name not in layers:
                layers[member.name] = f"layers/{len(layers)}.tar"
            names.append(layers[member.name])
        tags = _tags(item.get("RepoTags") if export_tags is None else export_tags[image_id])
        if image_id in entries:
            if rewritten[image_id]["Layers"] != names:
                raise ValueError("Conflicting image definitions in the same archive")
            existing = entries[image_id]["tags"]
            existing.extend(tag for tag in tags if tag not in existing)
            continue

        private_tag = f"{namespace}:{digest}"
        entries[image_id] = {"id": image_id, "tags": tags, "private_tag": private_tag}
        if target is None:
            entries[image_id]["architecture"] = parsed.get("architecture")
        config_name = digest + ".json"
        if target is not None:
            _write(target, config_name, io.BytesIO(config), len(config))
        rewritten[image_id] = {
            "Config": config_name,
            "Layers": names,
            "RepoTags": tags if export_tags is not None else [private_tag],
        }

    if export_tags is not None and entries.keys() != export_tags.keys():
        raise ValueError("Docker did not return all requested images")
    if target is None:
        return list(entries.values())
    for name, output_path in layers.items():
        member = _file(files, name)
        with source.extractfile(member) as stream:
            _write(target, output_path, stream, member.size)
    data = json.dumps(list(rewritten.values())).encode()
    _write(target, "manifest.json", io.BytesIO(data), len(data))
    return list(entries.values())


def _read_archive(stream, namespace, export_tags=None, output=None, runtime_base=False):
    limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
    if stream.seek(0, io.SEEK_END) > limit:
        raise ValueError("Image archive exceeds the upload size limit")
    stream.seek(0)
    compressed = stream.read(2) == b"\x1f\x8b"
    stream.seek(0)
    try:
        with ExitStack() as stack:
            if compressed:
                # Expand once with a hard limit before random access to large layers.
                expanded = stack.enter_context(tempfile.TemporaryFile())
                with gzip.GzipFile(fileobj=stream, mode="rb") as reader:
                    for block in iter(lambda: reader.read(1024 * 1024), b""):
                        if expanded.tell() + len(block) > limit:
                            raise ValueError("Expanded image archive exceeds the size limit")
                        expanded.write(block)
                expanded.seek(0)
                stream = expanded
            source = stack.enter_context(tarfile.open(fileobj=stream, mode="r:", tarinfo=_ImageMember))
            target = stack.enter_context(tarfile.open(fileobj=output, mode="w")) if output is not None else None
            return _process_archive(source, target, namespace, export_tags, limit, runtime_base)
    except (tarfile.TarError, _BadGzipFile, zlib.error, EOFError, json.JSONDecodeError,
            UnicodeDecodeError, RecursionError) as exc:
        raise ValueError("Invalid docker save archive") from exc


def inspect_archive(stream: BinaryIO) -> List[dict]:
    """Validate Docker metadata for offline storage without writing a second tar."""
    return _read_archive(stream, "offline")


@contextmanager
def prepare_upload(stream: BinaryIO, namespace: str, *, export_tags: Optional[Dict[str, List[str]]] = None,
                   runtime_base=False):
    """Yield a seekable Docker archive and its catalog entries. Never unpack files to disk."""
    with tempfile.TemporaryFile() as output:
        entries = _read_archive(stream, namespace, export_tags, output, runtime_base)
        output.seek(0)
        yield output, entries
