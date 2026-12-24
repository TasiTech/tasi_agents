"""Run on a dedicated Linux guest, never in the platform API or in a worker.

The only listener is a host-initiated virtio-vsock stream. Each stream owns
one networkless Docker container or bubblewrap process tree in this guest.
"""
from __future__ import annotations

from contextlib import ExitStack
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import select
import socket
import subprocess
import threading
import time
import uuid

if __package__:
    from .skill_mount import stage_skills
else:  # Standalone python -I in the dedicated guest.
    from runpy import run_path
    stage_skills = run_path(str(Path(__file__).with_name("skill_mount.py")))["stage_skills"]


HOST_CID = 2
PORT = 9700
MAX_FRAME = 8 * 1024 * 1024
DATA = Path("/var/lib/tasi-guest")
LABEL = "tasi.vm.guest=1"
DOCKER = ["/usr/bin/docker", "--host", "unix:///var/run/docker.sock"]
NATIVE_ROOT = Path("/opt/tasi-vm/rootfs")
CGROUP = Path("/sys/fs/cgroup")
NATIVE_UNIT = "tasi-native-"
NATIVE_LIMITS = {"memory.max": "1610612736", "memory.swap.max": "0",
                 "pids.max": "128", "cpu.max": "100000 100000"}
RELEASED = b'{"type":"released"}\n'
ERROR = b'{"type":"error","message":"VM session execution failed"}\n'
RUNTIME_ERROR = b'{"type":"error","code":"runtime"}\n'
LOG = logging.getLogger("tasi.guest")


class RuntimeUnavailable(RuntimeError):
    pass


def _docker(*args: str) -> str:
    return subprocess.run(
        [*DOCKER, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, timeout=10, check=True, text=True,
    ).stdout.strip()


def _managed(*filters: str) -> list[str]:
    return _docker("ps", "--all", "--quiet", "--no-trunc", "--filter", "label=" + LABEL,
                   *filters).splitlines()


def _data_mount(data: Path) -> None:
    if data.is_symlink() or not data.is_mount() or data.stat().st_uid != 0:
        raise RuntimeError("A dedicated root-owned data mount is required")
    data.chmod(0o700)


def initialize(data: Path, image: str) -> str:
    """Fail before accepting jobs if the data disk, limits or image are missing."""
    _data_mount(data)
    for container in _managed():
        _docker("rm", "--force", container)
    if _managed():
        raise RuntimeError("Guest still has outstanding containers")
    info = json.loads(_docker("info", "--format", "{{json .}}"))
    if (info.get("OSType") != "linux" or info.get("CgroupVersion") != "2"
            or info.get("CgroupDriver") in (None, "none")
            or not all(info.get(key) for key in ("MemoryLimit", "SwapLimit", "CpuCfsQuota", "PidsLimit"))
            or any("rootless" in value or "userns" in value for value in info.get("SecurityOptions", ()))):
        raise RuntimeError("Dedicated Docker engine and cgroup v2 controllers required")
    if not image or image.startswith("-"):
        raise ValueError("Invalid runtime image")
    metadata = json.loads(_docker("image", "inspect", "--format", "{{json .}}", image))
    if metadata["Config"].get("Volumes") or not re.fullmatch("sha256:[a-f0-9]{64}", metadata["Id"]):
        raise RuntimeError("Expected a preinstalled runtime image without implicit volumes")
    return metadata["Id"]


def _prepare_workspace(path: Path, uid: int):
    attachments = path / "attachments"
    if attachments.is_symlink() or (attachments.exists() and not attachments.is_dir()):
        raise ValueError("Invalid attachment mount point")
    attachments.mkdir(mode=0o700, exist_ok=True)
    os.chown(path, uid, uid)
    path.chmod(0o700)


class DockerTask:
    def __init__(self, path: Path, uid: int, image: str):
        _prepare_workspace(path, uid)
        self.path = path
        self.name = "tasi-session-" + uuid.uuid4().hex
        self.command = [
            "create", "--name", self.name, "--label", LABEL, "--pull=never", "--interactive",
            "--init", "--network=none", "--read-only", "--user", f"{uid}:{uid}",
            "--cap-drop=ALL", "--security-opt=no-new-privileges:true",
            "--cpus=1", "--memory=1536m", "--memory-swap=1536m", "--pids-limit=128",
            "--tmpfs", "/tmp:rw,nosuid,nodev,size=128m,mode=1777", "--log-driver=none",
            "--mount", f"type=bind,src={path},dst=/workspace,bind-propagation=rprivate",
            "--tmpfs", f"/workspace/attachments:rw,nosuid,nodev,noexec,size=40m,mode=0700,uid={uid},gid={uid}",
            "--workdir", "/workspace", "--env", "HOME=/workspace/.home",
            "--env", "PYTHONPATH=/opt/tasi", "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--entrypoint", "python", image, "-P", "-s", "-u", "-m", "src.agent.vm.worker",
        ]
        self.process = None
        self.created = False

    def mount_skills(self, source):
        index = self.command.index("--workdir")
        self.command[index:index] = [
            "--mount", f"type=bind,src={source},dst=/workspace/.skills,readonly",
            "--env", "TASI_SKILLS_MOUNTED=1",
        ]

    def start(self) -> socket.socket:
        _docker(*self.command)
        self.created = True
        # Separate create/start ensures we know exactly what to remove even if
        # the CLI exits abruptly or its interactive stream disconnects.
        worker, child = socket.socketpair()
        try:
            with child:
                self.process = subprocess.Popen(
                    [*DOCKER, "start", "--attach", "--interactive", self.name],
                    stdin=child, stdout=child, stderr=subprocess.DEVNULL,
                )
        except BaseException:
            worker.close()
            raise
        return worker

    def remove(self) -> None:
        try:
            if self.process is not None and self.process.poll() is None:
                self.process.kill()
                self.process.wait(timeout=3)
        finally:
            if self.created:
                _docker("rm", "--force", self.name)
            if _managed("--filter", "name=" + self.name):
                raise RuntimeError("Guest container still exists")


def _control(*args: str) -> str:
    return subprocess.run(
        ["/usr/bin/systemctl", "--no-pager", *args], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=5, check=True, text=True,
    ).stdout.strip()


def _native_units(pattern: str) -> str:
    return _control("list-units", "--all", "--plain", "--no-legend", pattern)


def initialize_native(data: Path) -> None:
    _data_mount(data)
    if (NATIVE_ROOT.is_symlink() or not NATIVE_ROOT.is_mount() or NATIVE_ROOT.stat().st_uid != 0
            or not os.statvfs(NATIVE_ROOT).f_flag & os.ST_RDONLY
            or not (NATIVE_ROOT / "opt/tasi/src/agent/vm/worker.py").is_file()
            or not os.access(NATIVE_ROOT / "usr/local/bin/python3.12", os.X_OK)):
        raise RuntimeError("Missing read-only worker root")
    if not {"cpu", "memory", "pids"} <= set((CGROUP / "cgroup.controllers").read_text().split()):
        raise RuntimeError("Native sessions require cgroup v2 controllers")
    if _native_units(NATIVE_UNIT + "*.service"):
        raise RuntimeError("Previous native sessions have not stopped")
    for tool in ("/usr/bin/bwrap", "/usr/bin/systemd-run"):
        if not os.access(tool, os.X_OK):
            raise RuntimeError("Missing native session tools")


class NativeTask:
    """systemd owns the cgroup. No untrusted input is sent until limits are verified."""

    def __init__(self, path: Path, uid: int, timeout: int):
        _prepare_workspace(path, uid)
        self.path = path
        self.name = NATIVE_UNIT + uuid.uuid4().hex + ".service"
        self.group = CGROUP / "system.slice" / self.name
        self.process = None
        # Only the service manager traverses the root-only data mount. Its
        # private bind is available to bwrap under a fixed, per-unit path.
        properties = (
            "BindsTo=tasi-vm-guest.service", "After=tasi-vm-guest.service",
            "Slice=system.slice", "KillMode=control-group", "TimeoutStopSec=2s",
            f"RuntimeMaxSec={timeout}s", "MemoryMax=1536M", "MemorySwapMax=0",
            "CPUQuota=100%", "CPUQuotaPeriodSec=100ms", "TasksMax=128",
            f"User={uid}", f"Group={uid}", "NoNewPrivileges=yes", "UMask=0077",
            "PrivateNetwork=yes", "RestrictAddressFamilies=AF_UNIX AF_NETLINK",
            "TemporaryFileSystem=/run", f"BindPaths={path}:/run/workspace",
        )
        self.command = [
            "/usr/bin/systemd-run", "--quiet", "--collect", "--pipe", "--wait",
            "--service-type=exec", "--unit=" + self.name,
            *("--property=" + prop for prop in properties),
            "/usr/bin/bwrap", "--die-with-parent", "--new-session", "--clearenv",
            "--unshare-user", "--disable-userns", "--unshare-pid", "--unshare-net",
            "--unshare-ipc", "--unshare-uts", "--unshare-cgroup", "--cap-drop", "ALL",
            "--ro-bind", str(NATIVE_ROOT), "/", "--dev", "/dev", "--proc", "/proc",
            "--bind", "/run/workspace", "/workspace",
            "--size", "134217728", "--perms", "1777", "--tmpfs", "/tmp",
            "--size", "41943040", "--perms", "0700", "--tmpfs", "/workspace/attachments",
            "--chdir", "/workspace", "--setenv", "HOME", "/workspace/.home",
            "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin",
            "--setenv", "PYTHONPATH", "/opt/tasi", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
            "--setenv", "TASI_VM_NATIVE_ROOT", "1",
            "--setenv", "OPENBLAS_NUM_THREADS", "1", "--setenv", "OMP_NUM_THREADS", "1",
            "--setenv", "PIP_NO_INDEX", "1", "--setenv", "PIP_DISABLE_PIP_VERSION_CHECK", "1",
            "/usr/local/bin/python3.12", "-P", "-s", "-u", "-c",
            "import os,runpy;"
            f"(os.getuid()=={uid} and os.getgid()=={uid}) or os._exit(1);os.write(1,b'R');"
            "runpy.run_module('src.agent.vm.worker',run_name='__main__')",
        ]

    def mount_skills(self, source):
        index = self.command.index("/usr/bin/bwrap")
        self.command.insert(index, f"--property=BindReadOnlyPaths={source}:/run/skills")
        index = self.command.index("--chdir")
        self.command[index:index] = [
            "--ro-bind", "/run/skills", "/workspace/.skills",
            "--setenv", "TASI_SKILLS_MOUNTED", "1",
        ]

    def start(self) -> socket.socket:
        worker, child = socket.socketpair()
        try:
            with child:
                self.process = subprocess.Popen(
                    self.command, stdin=child, stdout=child, stderr=subprocess.DEVNULL,
                    env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"},
                )
            worker.settimeout(8)
            if worker.recv(1) != b"R":
                raise RuntimeUnavailable("Native worker failed to start")
            for key, expected in NATIVE_LIMITS.items():
                if (self.group / key).read_text().strip() != expected:
                    raise RuntimeUnavailable("Native worker limits were not applied")
            return worker
        except BaseException:
            worker.close()
            raise

    def remove(self) -> None:
        if self.process is None:
            return
        if self.process.poll() is None and _native_units(self.name):
            try:
                _control("stop", self.name)
            except subprocess.CalledProcessError:
                # A clean exit can race with stop on a collected transient unit.
                pass
        self.process.wait(timeout=4)
        if _native_units(self.name):
            raise RuntimeError("Native session unit still exists")
        try:
            self.group.stat()
        except FileNotFoundError:
            return
        if "populated 0" not in (self.group / "cgroup.events").read_text().splitlines():
            raise RuntimeError("Native session cgroup remains populated")


def _object(line: bytes) -> dict:
    value = json.loads(line.decode("utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def _header(peer: socket.socket) -> tuple[dict, bytes, bytes]:
    deadline = time.monotonic() + 15
    data = bytearray()
    while len(data) <= MAX_FRAME:
        peer.settimeout(max(deadline - time.monotonic(), 0.001))
        chunk = peer.recv(65536)
        if not chunk or time.monotonic() > deadline:
            raise ValueError("No VM request header")
        data.extend(chunk)
        if b"\n" in chunk:
            line, _, remaining = bytes(data).partition(b"\n")
            if len(line) >= MAX_FRAME:
                break
            header = _object(line)
            if header.get("type") not in ("run", "run_native") or not all(
                isinstance(header.get(key), str) and header[key].strip() and len(header[key]) <= 1024
                for key in ("user_id", "session_id", "run_id")
            ):
                raise ValueError("Missing VM task identity")
            if header["type"] == "run_native":
                line = json.dumps({**header, "type": "run"}, ensure_ascii=False, separators=(",", ":"),
                                  allow_nan=False).encode()
                if len(line) >= MAX_FRAME:
                    raise ValueError("Worker frame too large")
            return header, line + b"\n", remaining
    raise ValueError("Request header too large")


def _relay(peer: socket.socket, worker: socket.socket, header: bytes, remaining: bytes, timeout: int):
    """Forward bounded records. Only the guest can acknowledge container removal."""
    deadline = time.monotonic() + timeout
    peer.settimeout(5)
    worker.settimeout(5)
    pending = {peer: bytearray(), worker: bytearray()}
    worker.sendall(header)
    while True:
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("Session deadline reached")
        sources = [peer] if remaining else select.select([peer, worker], [], [], left)[0]
        for source in sources:
            chunk = remaining or source.recv(65536)
            remaining = b""
            if not chunk:
                return
            buf = pending[source]
            for part in chunk.splitlines(keepends=True):
                buf.extend(part)
                if len(buf) > MAX_FRAME:
                    raise ValueError("Frame too large")
                if not part.endswith(b"\n"):
                    continue
                line = bytes(buf)
                buf.clear()
                if source is peer:
                    if _object(line).get("type") == "cancel":
                        return
                    worker.sendall(line)
                elif line.lstrip().startswith(b"{"):
                    # Never forward framing reserved for the VM supervisor.
                    if _object(line).get("type") == "released":
                        raise ValueError("Reserved guest control message")
                    peer.sendall(line)


def _key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class Guest:
    def __init__(self, data: Path, image: str, *, sessions=2, timeout=1800, factory=DockerTask,
                 native_factory=None):
        self.sessions = data / "sessions"
        self.sessions.mkdir(mode=0o700, exist_ok=True)
        if self.sessions.is_symlink():
            raise ValueError("Invalid session directory")
        self.image = image
        self.limit = sessions
        self.timeout = timeout
        self.factory = factory
        self.native_factory = native_factory
        self.lock = threading.Lock()
        self.active = set()

    def _reserve(self, user: str, session: str, native: bool):
        with self.lock:
            factory = self.native_factory if native else self.factory
            if factory is None:
                raise RuntimeUnavailable("Requested runtime is not installed")
            if session in self.active or len(self.active) >= self.limit:
                raise RuntimeError("Session is busy")
            owner = self.sessions / _key(user)
            if owner.is_symlink() or any(item != owner for item in self.sessions.iterdir()):
                raise ValueError("Data volume already belongs to another guest user")
            owner.mkdir(mode=0o700, exist_ok=True)
            path = owner / session
            path.mkdir(mode=0o700, exist_ok=True)
            if path.is_symlink():
                raise ValueError("Invalid session path")
            uid = 100000 + int(session[:7], 16)
            task = factory(path, uid, self.timeout if native else self.image)
            self.active.add(session)
            return task

    def handle(self, peer: socket.socket, cid: int):
        with peer:
            if cid != HOST_CID:
                return
            task = None
            mounts = ExitStack()
            error = b""
            try:
                request, line, rest = _header(peer)
                session = _key(request["session_id"])
                task = self._reserve(request["user_id"], session, request["type"] == "run_native")
                if request.get("config", {}).get("agent_class") in {"LoopAgent", "LiveAgent", "WorkflowAgent"}:
                    source = mounts.enter_context(stage_skills(task.path, request.get("skills")))
                    if source:
                        task.mount_skills(source)
                with task.start() as worker:
                    _relay(peer, worker, line, rest, self.timeout)
            except Exception as exc:
                error = RUNTIME_ERROR if isinstance(exc, RuntimeUnavailable) else ERROR
                LOG.warning("Guest session interrupted (%s)", type(exc).__name__)
            finally:
                if task is not None:
                    try:
                        task.remove()
                        mounts.close()
                    except Exception:
                        # Do not free the slot or acknowledge a possibly active task.
                        LOG.error("Guest session cleanup unconfirmed")
                        return
                    with self.lock:
                        self.active.remove(session)
            try:
                peer.settimeout(3)
                peer.sendall(error + RELEASED)
            except OSError:
                pass


def main():
    sessions = int(os.getenv("TASI_VM_GUEST_SESSIONS", "2"))
    timeout = int(os.getenv("TASI_VM_GUEST_TIMEOUT", "1800"))
    if os.geteuid() or not 1 <= sessions <= 64 or not 1 <= timeout <= 86400:
        raise RuntimeError("Invalid guest service configuration")
    with socket.socket(socket.AF_VSOCK, socket.SOCK_STREAM) as server:
        server.bind((socket.VMADDR_CID_ANY, PORT))
        backend = os.getenv("TASI_VM_GUEST_BACKEND", "docker")
        if backend not in {"docker", "native", "both"}:
            raise RuntimeError("Invalid guest runtime")
        image = ""
        if backend != "native":
            image = initialize(DATA, os.getenv("TASI_VM_GUEST_IMAGE", "tasi-agent-runtime:latest"))
        if backend != "docker":
            initialize_native(DATA)
        guest = Guest(DATA, image, sessions=sessions, timeout=timeout,
                      factory=DockerTask if image else None,
                      native_factory=NativeTask if backend != "docker" else None)
        available = threading.BoundedSemaphore(sessions + 2)
        server.listen(sessions + 2)

        def serve(peer, cid):
            try:
                guest.handle(peer, cid)
            finally:
                available.release()

        while True:
            peer, (cid, _) = server.accept()
            if cid != HOST_CID or not available.acquire(blocking=False):
                peer.close()
                continue
            threading.Thread(target=serve, args=(peer, cid), daemon=True).start()


if __name__ == "__main__":
    main()
