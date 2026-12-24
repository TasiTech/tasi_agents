"""Import an administrator-selected filesystem into a controlled session image."""
from __future__ import annotations

import asyncio
from contextlib import contextmanager, suppress
import gzip
import hashlib
import json
import logging
import os
import re
import selectors
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from .docker_backend import DOCKER, ISOLATION, _inspect
from .node import NodeError
from .server import send

if __package__ == "vm":  # The standalone controller has no Web service imports.
    from sandbox.image_archive import prepare_upload
else:
    from ..sandbox.image_archive import prepare_upload

LOG = logging.getLogger(__name__)
STATE = Path("/var/lib/tasi-execution/images")
ARCHIVE = re.compile("[0-9a-f]{64}")
IMAGE = re.compile("sha256:[0-9a-f]{64}")
LIMIT = 8 * 1024 ** 3
ENV = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C", "DOCKER_BUILDKIT": "0"}
CHECK = """import os, sys
sys.path.insert(0, '/opt/tasi')
import disk_guard
disk_guard.install(deny_namespace_changes=os.getenv('TASI_CONTAINER_RUNTIME') == 'runc')
from pathlib import Path
from src.agent.vm.worker import SessionTools
from src.agent.agents_manager import AgentsManager
from src.agent.vm.packages import verify_image_seed, verify_wheel_directory
from src.agent.vm.transfer import GuestFiles
import signal, sqlite3, ssl, subprocess
manager = Path('/opt/tasi/session_manager.py')
for target in (Path('/home'), Path('/workspace')):
    if target.is_symlink() or not target.is_dir():
        raise RuntimeError('Missing session mount point')
if not manager.is_file() or manager.is_symlink():
    raise RuntimeError('Missing session manager')
compile(manager.read_bytes(), str(manager), 'exec')
subprocess.run(['/usr/local/bin/python3.12','-I','-B','-c','import signal, socket, sqlite3, ssl'], check=True)
SessionTools(Path.cwd(), 'image-check', ['shell','python'])
verify_wheel_directory()
verify_image_seed()
subprocess.run(['/bin/sh','-c','exit 0'],check=True)
"""


def _record(archive_id):
    if not isinstance(archive_id, str) or not ARCHIVE.fullmatch(archive_id):
        raise ValueError("Invalid archive ID")
    return STATE / (archive_id + ".json")


def resolve_image(backend, archive_id):
    """Only the private controller ledger may select a Docker object by ID."""
    item = json.loads(_record(archive_id).read_bytes())
    if (item.get("deployment") != backend.deployment or item.get("worker") != backend.image
            or item.get("sandbox_mode", "kata") != backend.sandbox_mode
            or item.get("archive") != archive_id or not IMAGE.fullmatch(item.get("image", ""))):
        raise ValueError("No approved image for this archive")
    return item["image"]


def _command(*args, stream=None, script=None, timeout=600, discard=False):
    result = subprocess.run([*DOCKER, *args], env=ENV, timeout=timeout, check=True,
                            stdin=stream if script is None else None, input=script,
                            stdout=subprocess.DEVNULL if discard else subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    return (result.stdout or b"").decode().strip()


def _verified(backend, image, archive_id):
    info = _inspect("image", image)
    config = info.get("Config") or {}
    labels = config.get("Labels") or {}
    return (info.get("Id") == image and info.get("Os") == "linux"
            and not config.get("Volumes") and not config.get("OnBuild")
            and labels.get("io.tasi.session-worker") == "1"
            and labels.get("io.tasi.isolation") == ISOLATION
            and labels.get("io.tasi.archive") == archive_id
            and labels.get("io.tasi.runtime") == backend.image)


def _cached(backend, archive_id):
    try:
        return _verified(backend, resolve_image(backend, archive_id), archive_id)
    except (ValueError, OSError, RuntimeError, KeyError, TypeError):
        return False


def _install(backend, archive_id, stream):
    if not backend.isolation_ready:
        raise RuntimeError("Sandbox isolation unavailable")
    path = _record(archive_id)
    namespace = "tasi-sandbox-base-" + backend.deployment
    with prepare_upload(stream, namespace, runtime_base=True) as (clean, entries):
        if len(entries) != 1:
            raise ValueError("Select an archive containing a single Linux image")
        entry = entries[0]
        _command("image", "load", "--quiet", stream=clean)
    info = _inspect("image", entry["id"])
    conf = info.get("Config") or {}
    if (info.get("Id") != entry["id"] or conf.get("OnBuild") or conf.get("Volumes")
            or info.get("Architecture") != _inspect("image", backend.image).get("Architecture")):
        raise ValueError("Incompatible image")
    # Only full local digests enter the fixed build. The archive is supplied
    # by an administrator and its original image configuration is discarded.
    recipe = f"""FROM {backend.image[7:]} AS runtime
FROM {entry['id'][7:]}
COPY --from=runtime /usr/local/ /usr/local/
COPY --from=runtime /opt/tasi/ /opt/tasi/
ENV PATH=/usr/local/bin:/usr/bin:/bin PYTHONPATH=/opt/tasi RUNTIME_ROOT=/opt/tasi PYTHONDONTWRITEBYTECODE=1 PIP_NO_INDEX=1
LABEL io.tasi.session-worker=1 io.tasi.isolation={ISOLATION} io.tasi.runtime={backend.image} io.tasi.archive={archive_id}
WORKDIR /home
WORKDIR /workspace
WORKDIR /opt/tasi
USER 65534:65534
ENTRYPOINT ["python","-I","-B","/opt/tasi/session_manager.py"]
"""
    tag = f"tasi-sandbox-worker-{backend.deployment}:{archive_id}"
    _command("build", "--pull=false", "--network=none", "-q", "-t", tag, "-", script=recipe.encode())
    image = _inspect("image", tag)["Id"]
    if not IMAGE.fullmatch(image) or not _verified(backend, image, archive_id):
        raise ValueError("Unexpected build result")
    # The first execution of any uploaded code happens here in a restricted,
    # disposable container, without a user volume or any platform connection.
    probe = "tasi-image-check-" + uuid.uuid4().hex
    try:
        _command("run", "--name", probe, "--rm", "--pull=never", *backend.runtime_args, "--network=none", "--read-only",
                 "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=128",
                 "--memory=1024m", "--cpus=1", "--log-driver=none", "--user=65534:65534",
                 "--tmpfs=/tmp:rw,nosuid,nodev,size=128m,mode=1777", "--env=WORKSPACE_BASE_PATH=/tmp/test",
                 "--env=TASI_VM_WORKER=1", "--env=OPENBLAS_NUM_THREADS=1",
                 *backend._runtime_env("--env="), "--entrypoint=python",
                 image, "-P", "-s", "-B", "-c", CHECK, timeout=90, discard=True)
    except subprocess.TimeoutExpired:
        _command("container", "kill", probe, timeout=15)
        raise
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        json.dump(dict(image=image, archive=archive_id, deployment=backend.deployment,
                       worker=backend.image, sandbox_mode=backend.sandbox_mode), out)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, path)


def _snapshot_pins(backend, machine, session):
    if session is None:
        return None
    volume = backend.volume_name(machine)
    if backend.volume_gib(machine) != machine.data_gib:
        raise NodeError("conflict")
    name = "tasi-snapshot-read-" + uuid.uuid4().hex
    try:
        output = _command("run", "--name", name, "--rm", "--pull=never", *backend.runtime_args, "--network=none",
                          "--read-only", "--cap-drop=ALL", "--cap-add=DAC_OVERRIDE",
                          "--security-opt=no-new-privileges:true", "--pids-limit=32", "--log-driver=none",
                          "--user=0:0", "--cpus=1", "--memory=1024m",
                          "--mount", f"type=volume,src={volume},dst=/sessions,readonly,volume-nocopy",
                          "--entrypoint=/usr/local/bin/python3.12", backend.image,
                          "-I", "-B", "/opt/tasi/session_manager.py", "snapshot-pins",
                          hashlib.sha256(session.encode()).hexdigest(), timeout=45)
    except subprocess.TimeoutExpired:
        with suppress(subprocess.SubprocessError):
            _command("container", "stop", "--time", "3", name, timeout=10, discard=True)
        raise
    if len(output) > 65536:
        raise ValueError("Package selection exceeds snapshot limit")
    return json.loads(output)


def _save_archive(tag, stream):
    deadline = time.monotonic() + 240
    total = 0
    with subprocess.Popen([*DOCKER, "image", "save", tag], env=ENV, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        try:
            with selectors.DefaultSelector() as ready, gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=1, mtime=0) as zipped:
                ready.register(process.stdout, selectors.EVENT_READ)
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not ready.select(remaining):
                        raise TimeoutError("Docker archive export timed out")
                    block = os.read(process.stdout.fileno(), 1024 * 1024)
                    if not block:
                        break
                    total += len(block)
                    if total > LIMIT:
                        raise NodeError("size")
                    zipped.write(block)
            if process.wait(timeout=5) != 0 or not total:
                raise RuntimeError("Docker archive export failed")
        finally:
            if process.poll() is None:
                process.kill()


@contextmanager
def _container_archive(backend, node, user, generation, reference):
    with node.snapshot(user, generation) as (machine, session):
        base = backend._worker_image(machine.image, custom=True) if machine.image else backend.image
        pins = _snapshot_pins(backend, machine, session)
    tag = f"tasi-sandbox-saved-{backend.deployment}:{reference}-{uuid.uuid4().hex[:12]}"
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as archive:
        folder = Path(directory)
        dockerfile = f"FROM {base[7:]}\nLABEL io.tasi.snapshot={tag}\n"
        if pins is not None:
            marker = folder / "pins.json"
            marker.write_text(json.dumps(pins, separators=(",", ":")), encoding="ascii")
            marker.chmod(0o644)
            dockerfile += "COPY --chown=0:0 pins.json /usr/share/tasi-sandbox/python-pins.json\n"
        (folder / "Dockerfile").write_text(dockerfile, encoding="ascii")
        try:
            _command("build", "--pull=false", "--network=none", "-q", "-t", tag, directory, timeout=90)
            _save_archive(tag, archive)
        finally:
            with suppress(subprocess.SubprocessError, OSError):
                _command("image", "rm", tag, discard=True, timeout=15)
        archive.seek(0)
        yield archive


class ImageHandler:
    def __init__(self, backend):
        self.backend = backend
        self.lock = asyncio.Lock()

    async def snapshot(self, node, first, writer):
        user, generation, reference = first.get("user_id"), first.get("generation"), first.get("reference")
        if (set(first) != {"type", "user_id", "generation", "reference"} or not isinstance(user, str)
                or not 1 <= len(user) <= 128 or type(generation) is not int or generation < 1
                or not isinstance(reference, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,47}", reference)):
            raise NodeError("invalid")
        if self.lock.locked():
            raise NodeError("conflict")
        async with self.lock:
            snapshot = _container_archive(self.backend, node, user, generation, reference)
            stream = await asyncio.to_thread(snapshot.__enter__)
            try:
                size = stream.seek(0, os.SEEK_END)
                stream.seek(0)
                await send(writer, {"type": "archive", "size": size})
                while block := await asyncio.to_thread(stream.read, 1024 * 1024):
                    writer.write(block)
                    await asyncio.wait_for(writer.drain(), 12)
            finally:
                await asyncio.to_thread(snapshot.__exit__, None, None, None)

    async def __call__(self, first, reader, writer):
        key, size = first.get("archive_id"), first.get("size")
        if (not isinstance(key, str) or not ARCHIVE.fullmatch(key) or type(size) is not int
                or not 0 < size <= LIMIT or set(first) != {"type", "archive_id", "size"}):
            await send(writer, {"type": "error", "code": "image"})
            return
        if self.lock.locked():
            await send(writer, {"type": "error", "code": "busy"})
            return
        async with self.lock:
            try:
                if not await asyncio.to_thread(_cached, self.backend, key):
                    await send(writer, {"type": "upload"})
                    with tempfile.TemporaryFile() as stream:
                        digest = hashlib.sha256()
                        remaining = size
                        async with asyncio.timeout(900):
                            while remaining:
                                chunk = await reader.readexactly(min(1024 * 1024, remaining))
                                digest.update(chunk)
                                await asyncio.to_thread(stream.write, chunk)
                                remaining -= len(chunk)
                        if digest.hexdigest() != key:
                            raise ValueError("Archive checksum mismatch")
                        stream.seek(0)
                        await asyncio.to_thread(_install, self.backend, key, stream)
            except Exception as exc:
                operation = exc.cmd[len(DOCKER)] if isinstance(exc, subprocess.CalledProcessError) else "validate"
                LOG.warning("Image preparation failed at %s (%s)", operation, type(exc).__name__)
                await send(writer, {"type": "error", "code": "image"})
                return
            await send(writer, {"type": "ready", "archive_id": key})
