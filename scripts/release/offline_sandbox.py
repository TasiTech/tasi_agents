"""Stage selected docker-save files; provision them via TASI's normal isolated image pipeline."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shutil
import stat
import sys
from tempfile import mkstemp

ID = re.compile(r"[a-f0-9]{64}")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\.(?:tar(?:\.gz)?|tgz)", re.I)
BUILTIN_MANIFEST = {"version": 1, "builtin": True, "default": None, "images": []}
ADMIN_PASSWORD_FILE = Path("/run/tasi-bootstrap/admin-password")


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as data:
        for block in iter(lambda: data.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"Expected a regular file: {path}")
    return path


def archives(files, store, discover):
    for path in files:
        yield regular(path), path.name, "upload", None, False
    if discover is not None:
        for path in sorted(discover.glob("tasi-sandbox-*")):
            if path not in files and NAME.fullmatch(path.name) and path.is_file():
                yield regular(path), path.name, "upload", None, True
    if store is None:
        return
    if store.is_symlink() or not store.is_dir():
        raise ValueError("Expected the managed .sandbox-control/vm-images directory")
    for folder in sorted(store.iterdir()):
        if not ID.fullmatch(folder.name):
            continue
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("Invalid managed archive directory")
        meta = json.loads(regular(folder / "metadata.json").read_bytes())
        payload = regular(folder / "archive")
        if meta["id"] != folder.name or meta["size"] != payload.stat().st_size:
            raise ValueError("Managed archive metadata mismatch")
        yield payload, meta["filename"], meta.get("source", "upload"), folder.name, False


def validate(manifest):
    if manifest == BUILTIN_MANIFEST:
        return
    if manifest.get("version") != 1 or not manifest.get("images"):
        raise ValueError("Provide at least one --sandbox-image or --sandbox-store")
    ids = set()
    for image in manifest["images"]:
        if (not ID.fullmatch(image["id"]) or image["id"] in ids
                or not NAME.fullmatch(image["filename"]) or image["source"] not in ("upload", "snapshot")):
            raise ValueError("Invalid sandbox manifest entry")
        ids.add(image["id"])
    if manifest["default"] not in ids:
        raise ValueError("--default-sandbox-image must identify a bundled archive by SHA-256")


def stage(destination, files, store, default, *, builtin=False, discover=None, architecture=None):
    if builtin:
        if files or store is not None or default is not None or discover is not None:
            raise ValueError("The builtin worker cannot be combined with custom image options")
        destination.mkdir(parents=True, exist_ok=False)
        (destination / "manifest.json").write_text(json.dumps(BUILTIN_MANIFEST, indent=2) + "\n", encoding="utf-8")
        return
    inspector = Path(__file__).resolve().parents[2] / "src/agent/sandbox/image_archive.py"
    inspect_archive = runpy.run_path(str(inspector))["inspect_archive"]
    destination.mkdir(parents=True, exist_ok=False)
    images = {}
    for source, filename, kind, expected, auto in archives(files, store, discover):
        key = digest(source)
        if expected and expected != key:
            raise ValueError(f"Sandbox archive checksum mismatch: {filename}")
        if key in images:
            continue
        archived = destination / key
        shutil.copyfile(source, archived)
        if digest(archived) != key:
            raise ValueError("Sandbox archive changed while copying")
        with archived.open("rb") as data:
            entries = inspect_archive(data)
        if len(entries) != 1:
            raise ValueError(f"Each sandbox archive must contain a single Linux image: {filename}")
        if architecture is not None and entries[0].get("architecture") != architecture:
            if not auto or key == default:
                raise ValueError(f"Sandbox archive must match linux/{architecture}: {filename}")
            archived.unlink()
            print(f"Skipping incompatible sandbox archive for linux/{architecture}: {filename}")
            continue
        images[key] = dict(id=key, filename=filename, source=kind)
        print(f"Sandbox {key}  {filename}")
    if not images and discover is not None and default is None:
        manifest = BUILTIN_MANIFEST
        print("Using the packaged Kata worker as the default sandbox")
    else:
        manifest = dict(version=1, default=default or next(iter(images), None), images=list(images.values()))
    validate(manifest)
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def _read_bootstrap_password():
    path = ADMIN_PASSWORD_FILE
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    if path.is_symlink():
        raise RuntimeError("Refusing a linked bootstrap password file")
    with os.fdopen(os.open(path, flags), "rb") as stream:
        metadata = os.fstat(stream.fileno())
        if (not stat.S_ISREG(metadata.st_mode) or
                (os.name == "posix" and (metadata.st_uid != os.geteuid() or metadata.st_mode & 0o077))):
            raise RuntimeError("Expected a private bootstrap password file owned by the installer")
        encoded = stream.read(34)
    if not re.fullmatch(rb"[A-Za-z0-9_-]{32}\n", encoded):
        raise RuntimeError("Invalid saved bootstrap password. Configure DEFAULT_ADMIN_PASSWORD to continue.")
    return encoded[:-1].decode("ascii")


def _bootstrap_password():
    try:
        return _read_bootstrap_password()
    except FileNotFoundError:
        pass
    # Publish a complete 0600 file without replacing one saved by another
    # installer. Persist the credential before attempting to create the account.
    password = secrets.token_urlsafe(24)
    fd, temporary = mkstemp(dir=str(ADMIN_PASSWORD_FILE.parent), prefix=".admin-password-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write((password + "\n").encode("ascii"))
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, str(ADMIN_PASSWORD_FILE))
        except FileExistsError:
            return _read_bootstrap_password()
        return password
    finally:
        os.unlink(temporary)


def provision_admin():
    from src.api.sys_api import user_api

    users = user_api._read_user_store().get("users", {})
    if any(user.get("role") == "admin" for user in users.values()):
        return
    if users:
        raise RuntimeError("Existing accounts without an administrator. Restore the administrator before installing.")
    configured = os.getenv("DEFAULT_ADMIN_PASSWORD")
    if configured:
        user_api.ensure_default_admin_from_env()
        print("Initial administrator created using .env settings.", flush=True)
        return

    # Only this short-lived, offline container has access to the bootstrap directory.
    os.environ["DEFAULT_ADMIN_PASSWORD"] = _bootstrap_password()
    try:
        user_api.ensure_default_admin_from_env()
    finally:
        if configured is None:
            os.environ.pop("DEFAULT_ADMIN_PASSWORD", None)
        else:
            os.environ["DEFAULT_ADMIN_PASSWORD"] = configured
    print("Initial admin password is available in .bootstrap/admin-password. Change it after signing in.", flush=True)


def seed(directory):
    # Runs in the API image without network or a Docker socket. The controller
    # alone can load the normalized filesystem and approve it in a temporary sandbox.
    from src.agent.sandbox import sandbox_service
    from src.agent.vm import settings, wire

    manifest = json.loads(regular(directory / "manifest.json").read_bytes())
    validate(manifest)
    inventory = wire.admin("instances")
    if inventory.get("isolation_ready") is not True:
        raise RuntimeError("Sandbox isolation is not ready")
    store = sandbox_service.vm_image_store()
    current = settings.execution()
    known = {item["id"] for item in store.images()}
    bundled = set()
    for image in manifest["images"]:
        key = image["id"]
        path = regular(directory / key)
        if digest(path) != key:
            raise ValueError("Bundled image checksum mismatch")
        if key not in known:
            with path.open("rb") as stream:
                result = store.upload(stream, image["filename"], source=image["source"])
            if result["id"] != key:
                raise ValueError("Imported image checksum mismatch")
        wire.prepare_stored_image(key)
        bundled.add(key)
        print(f"Verified sandbox image {image['filename']}", flush=True)
    if current.revision == "0" * 32 and manifest["default"] is not None:
        settings.update_execution(current.model_copy(update={"archive_id": manifest["default"]}), "offline-installer")
    elif current.archive_id and current.archive_id not in bundled:
        wire.prepare_stored_image(current.archive_id)
    provision_admin()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action")
    build = sub.add_parser("stage")
    build.add_argument("destination", type=Path)
    build.add_argument("--image", action="append", type=Path, default=[])
    build.add_argument("--store", type=Path)
    build.add_argument("--default")
    build.add_argument("--builtin", action="store_true")
    build.add_argument("--discover", type=Path)
    build.add_argument("--architecture", choices=("amd64", "arm64"))
    sub.add_parser("seed").add_argument("directory", type=Path)
    opts = parser.parse_args()
    if opts.action is None:
        parser.error("an action is required: stage or seed")
    try:
        if opts.action == "stage":
            stage(opts.destination, opts.image, opts.store, opts.default, builtin=opts.builtin,
                  discover=opts.discover, architecture=opts.architecture)
        else:
            seed(opts.directory)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        sys.exit(f"Sandbox {opts.action} failed: {exc}")
