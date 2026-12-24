"""Package the dependency directories of a stopped sandbox, never its chat workspace."""
from __future__ import annotations

import os
import re
import tarfile
import tempfile
import uuid
from pathlib import PurePosixPath


SEED_LABEL = "tasi.sandbox.environment"
DEPENDENCIES = (".venv", "deps", "node_modules")
EXCLUDED = {".git", ".env", ".npmrc", ".netrc", ".ssh", ".aws", ".docker", "pip.conf", "__pycache__"}


def _copy_dependency(container, name, destination, seed, limit):
    from docker.errors import NotFound

    try:
        chunks, info = container.get_archive("/workspace/" + name)
    except NotFound:
        return False
    if info.get("linkTarget"):
        chunks.close()
        raise ValueError(f"The {name} directory must not be a link")
    # Docker reads the bind mount in the container's filesystem namespace. Never
    # dereference links such as .venv/bin/python on the API host.
    with tempfile.TemporaryFile() as raw:
        for chunk in chunks:
            if raw.tell() + len(chunk) > limit:
                raise ValueError("Sandbox dependency archive exceeds the size limit")
            raw.write(chunk)
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode="r:") as source:
            for item in source:
                path = PurePosixPath(item.name)
                if not path.parts or path.parts[0] != name or ".." in path.parts:
                    raise ValueError("Unexpected sandbox dependency path")
                if len(path.parts) == 1 and not item.isdir():
                    raise ValueError(f"The {name} environment must be a directory")
                if any(part in EXCLUDED or part.startswith(".env.") for part in path.parts):
                    continue
                if not (item.isfile() or item.isdir() or item.issym() or item.islnk()):
                    raise ValueError("Unsupported file type in sandbox environment")
                if item.islnk():
                    target = PurePosixPath(item.linkname)
                    if not target.parts or target.parts[0] != name or ".." in target.parts:
                        raise ValueError("Unexpected hard link in sandbox environment")
                    item.linkname = f"{seed}/{target}"
                if destination.offset + item.size > limit:
                    raise ValueError("Sandbox dependency archive exceeds the size limit")
                item.name = f"{seed}/{path}"
                item.pax_headers = {}
                item.uid = item.gid = 0
                item.uname = item.gname = ""
                item.mode = 0o755 if item.isdir() or item.mode & 0o111 else 0o644
                destination.addfile(item, source.extractfile(item) if item.isfile() else None)
    return True


def save_environment(api, container):
    """Commit a fresh, never-started container so runtime identity and mounts stay out."""
    seed = "tasi-env-" + uuid.uuid4().hex
    limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
    with tempfile.TemporaryFile() as archive:
        with tarfile.open(fileobj=archive, mode="w") as destination:
            directory = tarfile.TarInfo(seed)
            directory.type = tarfile.DIRTYPE
            directory.mode = 0o755
            destination.addfile(directory)
            for name in DEPENDENCIES:
                if _copy_dependency(container, name, destination, seed, limit):
                    # Ordinary docker run has no workspace mount. Preserve console
                    # script shebangs that refer to /workspace/.venv/bin/python.
                    link = tarfile.TarInfo(f"workspace/{name}")
                    link.type = tarfile.SYMTYPE
                    link.linkname = f"/{seed}/{name}"
                    destination.addfile(link)
        archive.seek(0)
        image_id = container.attrs["Image"]
        staging = api.containers.create(image_id, network_mode="none")
        try:
            if not staging.put_archive("/", archive):
                raise ValueError("Could not package the sandbox environment")
            return staging.commit(changes=[
                f"LABEL {SEED_LABEL}={seed}",
                "WORKDIR /workspace",
                "ENV PATH=/workspace/.venv/bin:/workspace/node_modules/.bin:$PATH",
                "ENV PYTHONPATH=/workspace/deps:$PYTHONPATH",
            ], pause=False)
        finally:
            staging.remove(v=True)


# Run synchronously inside the constrained sandbox before its first command.
# A pre-existing user environment takes precedence over the image defaults.
_RESTORE = """
set -eu
seed="/$1"
shift
for name do
    target="/workspace/$name"
    if [ -d "$seed/$name" ] && [ ! -e "$target" ] && [ ! -L "$target" ]; then
        temp="$(mktemp -d /workspace/.restore-XXXXXXXX)"
        trap 'rm -rf "$temp"' EXIT
        cp -RP "$seed/$name" "$temp/$name"
        mv "$temp/$name" "$target"
        rmdir "$temp"
        trap - EXIT
    fi
done
"""


def restore_environment(container, seed: str):
    if not re.fullmatch(r"tasi-env-[a-f0-9]{32}", seed):
        raise ValueError("Invalid sandbox environment identifier")
    result = container.exec_run(["/bin/sh", "-c", _RESTORE, "restore", seed, *DEPENDENCIES])
    if result.exit_code != 0:
        raise ValueError("Could not initialize dependencies from the sandbox image")
