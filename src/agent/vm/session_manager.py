"""Linux user-container PID 1 and its root-only 'docker exec -i ... run' bridge.

This file is installed on its own. Never import worker or workspace code here.
"""
from __future__ import annotations

import hashlib
from contextlib import ExitStack
import json
import os
import re
from pathlib import Path
import select
import shutil
import signal
import socket
import sqlite3
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time

if __package__:
    from .skill_mount import stage_skills
else:  # Standalone python -I; never add the workspace to sys.path.
    from runpy import run_path
    stage_skills = run_path(str(Path(__file__).with_name("skill_mount.py")))["stage_skills"]


DATA = Path("/sessions")
TEMP = Path("/tmp")
CONTROL = Path("/run/tasi-session-manager/control.sock")
ACCESS_GROUP = 65533
MANAGER_UID = 65535
WORKER = ["/usr/local/bin/python3.12", "-I", "-B", "-u", "/opt/tasi/session_manager.py", "worker"]
MAX_FRAME = 8 * 1024 * 1024
RELEASED = b'{"type":"released"}\n'
OUTPUT_TYPES = {"inputs", "model", "review", "kb", "chunk", "artifact", "tool_status"}


class Rejected(Exception):
    """Only fixed protocol codes cross the root boundary."""


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _read_frame(line: bytes) -> dict:
    if not line or len(line) > MAX_FRAME:
        raise ValueError("Invalid frame size")
    obj = json.loads(line.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("Invalid frame")
    return obj


def _header(peer: socket.socket):
    peer.settimeout(5)
    # Only the trusted exec shim supplies this limit. Never take it from JSON.
    raw = b""
    while len(raw) < 4:
        chunk = peer.recv(4 - len(raw))
        if not chunk:
            raise ValueError("Incomplete exec metadata")
        raw += chunk
    gib, = struct.unpack("!I", raw)
    if not 1 <= gib <= 65536:
        raise ValueError("Invalid volume quota")
    buf = bytearray()
    deadline = time.monotonic() + 15
    while len(buf) < MAX_FRAME and time.monotonic() < deadline:
        data = peer.recv(65536)
        if not data:
            break
        buf.extend(data)
        if b"\n" in data:
            first, _, rest = bytes(buf).partition(b"\n")
            req = _read_frame(first + b"\n")
            if req.get("type") not in ("run", "run_native") or not all(
                isinstance(req.get(k), str) and req[k].strip() and len(req[k]) <= 1024
                for k in ("user_id", "session_id", "run_id")
            ):
                raise ValueError("Invalid request")
            return gib << 30, req, first + b"\n", rest
    raise ValueError("No session request")


def _storage(root: Path, limit: int) -> None:
    """Bound both disk use and inspection work. Open children relative to pinned directories."""
    deadline, count, used = time.monotonic() + 3, 0, 0
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW

    def scan(fd, depth):
        nonlocal count, used
        if depth > 48:
            raise Rejected("storage")
        with os.scandir(fd) as entries:
            for entry in entries:
                count += 1
                if count > 200_000 or time.monotonic() > deadline:
                    raise Rejected("storage")
                try:
                    info = entry.stat(follow_symlinks=False)
                    used += max(info.st_size, info.st_blocks * 512)
                    if used > limit:
                        raise Rejected("storage")
                    if stat.S_ISDIR(info.st_mode):
                        child = os.open(entry.name, flags, dir_fd=fd)
                        try:
                            scan(child, depth + 1)
                        finally:
                            os.close(child)
                except FileNotFoundError:
                    continue  # Another turn finished writing a temporary file.
    try:
        fd = os.open(root, flags)
        try:
            scan(fd, 0)
        finally:
            os.close(fd)
    except OSError as exc:
        raise Rejected("storage") from exc


def _directory(path: Path, uid=0, gid=0, mode=0o700, *, previous_uid=0):
    path.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        # No CAP_FOWNER is needed, even if the previous turn changed its mode.
        if os.fstat(fd).st_uid not in (0, uid, previous_uid):
            raise RuntimeError("Unexpected directory owner")
        os.fchown(fd, 0, gid)
        os.fchmod(fd, mode)
        if uid:
            os.fchown(fd, uid, gid)
    finally:
        os.close(fd)


def _workspace_owner(work, uid, session_uid, limit):
    try:
        entry = work.lstat()
    except FileNotFoundError:
        return
    previous = entry.st_uid
    if previous == uid or not stat.S_ISDIR(entry.st_mode):
        return
    if previous not in (0, session_uid):
        raise RuntimeError("Unexpected workspace owner")
    # The session is reserved and its old container or worker processes are
    # gone. Change the directory itself last so an interrupted change is retried.
    _storage(work, limit)
    for _, directories, files, fd in os.fwalk(work):
        for name in directories + files:
            info = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if info.st_uid == previous:
                os.chown(name, uid, session_uid, dir_fd=fd, follow_symlinks=False)


def _discard(path: Path):
    """Only after all processes for this UID have gone. Never descend through a link."""
    try:
        entry = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISDIR(entry.st_mode):
        if not shutil.rmtree.avoids_symlink_attacks:
            raise RuntimeError("Directory descriptor support required")
        shutil.rmtree(path)
    else:
        path.unlink()


def _kill_workers(uid: int):
    """The container has its own PID namespace. Use pidfds to avoid PID reuse races."""
    if uid < 10000:
        raise RuntimeError("Invalid session identity")
    deadline = time.monotonic() + 4
    clean = False
    while True:
        found = False
        for name in os.listdir("/proc"):
            if not name.isdigit():
                continue
            try:
                fd = os.pidfd_open(int(name))
                try:
                    with open(f"/proc/{name}/status", "rb") as status:
                        row = next(line for line in status if line.startswith(b"Uid:"))
                    if int(row.split()[1]) == uid:
                        found = True
                        signal.pidfd_send_signal(fd, signal.SIGKILL)
                finally:
                    os.close(fd)
            except (ProcessLookupError, FileNotFoundError):
                continue
        if clean and not found:
            return
        clean = not found
        if time.monotonic() > deadline:
            raise RuntimeError("Session cleanup unconfirmed")
        time.sleep(.03)


def _kill_docker_workers(uid: int):
    if os.getpid() != 1 or uid < 10000 or uid >= ACCESS_GROUP:
        raise RuntimeError("Expected a private PID namespace and session UID")
    # Older hosts lack pidfds. The kernel checks the sender's session UID for
    # every signal, so PID reuse cannot cause a signal to another session.
    command = [*WORKER[:-1], "kill-session"]
    deadline = time.monotonic() + 4
    clean = False
    while time.monotonic() < deadline:
        subprocess.run(command, user=uid, group=uid, extra_groups=[], cwd="/opt/tasi",
                       env={"PATH": "/usr/local/bin:/usr/bin:/bin"}, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2, check=True)
        remaining = False
        for name in os.listdir("/proc"):
            if name.isdigit():
                try:
                    with open(f"/proc/{name}/status", "rb") as status:
                        rows = dict(line.split(b":", 1) for line in status if b":" in line)
                except (ProcessLookupError, FileNotFoundError):
                    continue
                if int(rows[b"Uid"].split()[0]) == uid and rows[b"State"].split()[0] not in (b"Z", b"X"):
                    remaining = True
                    break
        if clean and not remaining:
            return
        clean = not remaining
        time.sleep(.03)
    raise RuntimeError("Session cleanup unconfirmed")


def _signal_session():
    uid = os.getuid()
    if not 10000 <= uid < ACCESS_GROUP or os.getresuid() != (uid, uid, uid):
        raise RuntimeError("Expected an unprivileged session UID")
    with open("/proc/self/status", "rb") as status:
        if int(next(line.split()[1] for line in status if line.startswith(b"CapEff:")), 16):
            raise RuntimeError("Session signal helper must have no capabilities")
    try:
        os.kill(-1, signal.SIGKILL)
    except (PermissionError, ProcessLookupError):
        pass


def _native_command(work, temp, entry, skills=None):
    command = ["/usr/bin/bwrap", "--die-with-parent", "--new-session", "--unshare-user",
               "--unshare-net", "--unshare-ipc", "--unshare-uts", "--cap-drop", "ALL",
               "--setenv", "TASI_KATA_NATIVE", "1"]
    for path in ("/usr", "/bin", "/sbin", "/lib", "/lib64", "/etc", "/opt/tasi"):
        command.extend(("--ro-bind-try", path, path))
    # Reuse the read-only view of this user's Kata PID namespace. Docker's
    # masked proc mounts prevent unprivileged remounting of a fresh procfs.
    command.extend(("--dev", "/dev", "--ro-bind", "/proc", "/proc", "--size", "134217728", "--perms", "1777", "--tmpfs", "/tmp",
                    "--bind", str(work), "/home/agent/workspace", "--symlink", "/home/agent/workspace", "/workspace",
                    "--setenv", "HOME", "/home/agent", "--perms", "0700", "--dir", str(temp),
                    "--chdir", "/home/agent/workspace"))
    if skills is not None:
        command.extend(("--ro-bind", str(skills), "/home/agent/workspace/.skills"))
    return [*command, *entry]


class Task:
    def __init__(self, work: Path, temp: Path, uid: int, *, native=False):
        self.work, self.temp, self.uid = work, temp, uid
        self.process = None
        self.prepared = False
        self.native = native
        self.plain_docker = os.getenv("TASI_CONTAINER_RUNTIME") == "runc"
        self.root_user = False
        self.runc_session_root = False
        self.manager_uid = 0
        self.layer = None
        self.agent_user = False
        self.online = False
        self.mcp_network = False
        self.skills = None
        self.mounts = ExitStack()

    def prepare(self, limit):
        uid = 0 if self.root_user else self.uid
        for directory in (self.work.parent, self.temp.parent):
            _directory(directory, self.manager_uid, self.uid, mode=0o710)
        if self.plain_docker:
            _workspace_owner(self.work, uid, self.uid, limit)
        _directory(self.work, uid, self.uid, previous_uid=self.uid if self.root_user else 0)
        if self.layer:
            _directory(self.layer, self.uid, self.uid)
        _discard(self.work / "attachments")
        _discard(self.temp)
        _directory(self.temp, uid, self.uid)
        self.prepared = True

    def start(self):
        env = {
            **{key: os.environ[key] for key in ("TASI_VCPUS", "TASI_MEMORY_MIB", "TASI_WORKSPACE_GIB")},
            "HOME": str(self.work / ".home"), "TMPDIR": str(self.temp),
            "PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8",
            "PYTHONPATH": "/opt/tasi", "PYTHONDONTWRITEBYTECODE": "1",
            "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
            "PIP_NO_INDEX": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        }
        worker, child = socket.socketpair()
        if self.plain_docker:
            env["TASI_CONTAINER_RUNTIME"] = "runc"
            if self.runc_session_root:
                env["TASI_RUNC_ROOT"] = "2"
            else:
                env["TASI_RUNC_ROOT" if self.root_user else "TASI_AGENT_USER"] = "1"
        if self.layer:
            env["TASI_PACKAGE_DIR"] = str(self.layer)
        if self.skills is not None:
            env["TASI_SKILLS_MOUNTED"] = "1"
            if not self.native and self.skills != self.work / ".skills":
                env["TASI_SKILLS_SOURCE"] = str(self.skills)
        if self.mcp_network:
            env["TASI_MCP_NETWORK"] = "1"
            if os.getenv("TASI_SESSION_PRIVATE") == "1":
                env["TASI_MCP_PRIVATE"] = "1"
        if self.online:
            if os.getenv("TASI_SESSION_SSH") == "1":
                env["TASI_SESSION_SSH"] = "1"
            url = "http://127.0.0.1:18080"
            env.update(http_proxy=url, https_proxy=url, HTTP_PROXY=url, HTTPS_PROXY=url,
                       no_proxy="localhost,127.0.0.1,::1", NO_PROXY="localhost,127.0.0.1,::1",
                       PIP_NO_CACHE_DIR="1", TASI_SESSION_WEB="1")
            env.pop("PIP_NO_INDEX")
        try:
            with child:
                command = _native_command(self.work, self.temp, WORKER, self.skills) if self.native else WORKER
                if self.agent_user:
                    command = [*WORKER[:-1], "agent"]
                self.process = subprocess.Popen(
                    command, cwd=self.work, env=env,
                    user=0 if self.root_user else self.uid, group=0 if self.root_user else self.uid,
                    extra_groups=[ACCESS_GROUP, self.uid] if self.root_user else [ACCESS_GROUP],
                    umask=0o077, start_new_session=True,
                    stdin=child, stdout=child, stderr=subprocess.DEVNULL, close_fds=True,
                )
            return worker
        except BaseException:
            worker.close()
            raise

    def remove(self):
        if not self.prepared:
            return
        if self.process is not None:
            if self.root_user:
                # The controller removes the whole container before it can admit
                # another turn. UID-based cleanup would include the supervisor.
                self.process.kill()
            else:
                (_kill_docker_workers if self.plain_docker else _kill_workers)(self.uid)
            self.process.wait(timeout=2)
        self.mounts.close()
        _discard(self.work / "attachments")
        _discard(self.temp)


def _relay(peer, worker, first, rest, check, timeout):
    deadline = time.monotonic() + timeout
    next_check = time.monotonic() + 2
    worker.settimeout(5)
    peer.settimeout(5)
    worker.sendall(first)
    pending = {peer: bytearray(), worker: bytearray()}
    while True:
        now = time.monotonic()
        if now >= deadline:
            raise Rejected("timeout")
        if now >= next_check:
            check()
            next_check = time.monotonic() + 2
        delay = max(0, min(deadline, next_check) - time.monotonic())
        for source in ([peer] if rest else select.select([peer, worker], [], [], delay)[0]):
            chunk, rest = rest or source.recv(65536), b""
            if not chunk:
                if source is peer:
                    return b""
                raise Rejected("worker_failed")
            buf = pending[source]
            buf.extend(chunk)
            while b"\n" in buf:
                end = buf.index(b"\n") + 1
                line = bytes(buf[:end])
                del buf[:end]
                kind = _read_frame(line).get("type")
                if source is peer:
                    if kind == "cancel":
                        return b""
                    if kind not in ("reply", "delta", "end"):
                        raise ValueError("Invalid controller message")
                    worker.sendall(line)
                elif kind == "done":
                    return b'{"type":"done"}\n'
                elif kind == "error":
                    raise Rejected("worker_failed")
                elif kind in OUTPUT_TYPES:
                    peer.sendall(line)
                else:
                    raise ValueError("Reserved control frame")
            if len(buf) >= MAX_FRAME:
                raise ValueError("Frame too large")


class Manager:
    def __init__(self, sessions=2, timeout=1800, *, root_enabled=False, isolated_root=False):
        self.limit, self.timeout = (1 if root_enabled else sessions), timeout
        self.root_enabled = root_enabled
        self.isolated_root = isolated_root
        self.lock = threading.Lock()
        self.active = set()

    def _identity(self, user, key):
        # IDs are persistent and never reused, even across container recreation.
        db = sqlite3.connect(DATA / ".manager" / "sessions.sqlite3")
        try:
            with db:
                db.execute("CREATE TABLE IF NOT EXISTS owner(id INTEGER PRIMARY KEY, name TEXT)")
                db.execute("CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, name TEXT UNIQUE)")
                db.execute("INSERT OR IGNORE INTO owner VALUES(1,?)", (user,))
                if db.execute("SELECT name FROM owner WHERE id=1").fetchone() != (user,):
                    raise Rejected("conflict")
                db.execute("INSERT OR IGNORE INTO sessions(name) VALUES(?)", (key,))
                uid = 10000 + db.execute("SELECT id FROM sessions WHERE name=?", (key,)).fetchone()[0]
                if not 10000 < uid < ACCESS_GROUP:
                    raise Rejected("capacity")
                return uid
        finally:
            db.close()

    def reserve(self, req):
        key = _hash(req["session_id"])
        with self.lock:
            if key in self.active:
                raise Rejected("conflict")
            if len(self.active) >= self.limit:
                raise Rejected("capacity")
            uid = self._identity(_hash(req["user_id"]), key)
            task = Task(DATA / key / "work", TEMP / key / "temp", uid, native=req["type"] == "run_native")
            task.manager_uid = MANAGER_UID if self.root_enabled else 0
            if task.plain_docker and task.native:
                raise Rejected("runtime")
            agent = req.get("config", {}).get("agent_class")
            if not task.native and agent in {"LoopAgent", "LiveAgent", "WorkflowAgent"}:
                layer = os.getenv("TASI_ROOT_LAYER", "")
                if task.plain_docker:
                    if self.isolated_root:
                        if not re.fullmatch(r"[0-9a-f]{64}", layer):
                            raise Rejected("resources")
                        task.runc_session_root = True
                        task.layer = task.work.parent / ("packages-runc-" + layer)
                    elif layer:
                        raise Rejected("resources")
                    else:
                        task.root_user = self.root_enabled
                elif re.fullmatch("[0-9a-f]{64}", layer):
                    task.layer = task.work.parent / ("packages-" + layer)
                else:
                    task.agent_user = True
                task.online = os.getenv("TASI_SESSION_NETWORK") == "1"
            # Discovery gets only the managed HTTP client, never a package layer
            # or general network environment for arbitrary stdio commands.
            task.mcp_network = task.online or (not task.native and agent == "McpDiscovery"
                                                and os.getenv("TASI_SESSION_NETWORK") == "1")
            self.active.add(key)
        return key, task

    def handle(self, peer):
        task = None
        result = b""
        with peer:
            try:
                limit, req, first, rest = _header(peer)
                key, task = self.reserve(req)
                task.prepare(limit)
                if req.get("config", {}).get("agent_class") in {"LoopAgent", "LiveAgent", "WorkflowAgent"}:
                    task.skills = task.mounts.enter_context(stage_skills(
                        task.work, req.get("skills"), in_workspace=task.plain_docker and not task.runc_session_root,
                        owner=task.manager_uid,
                    ))
                _storage(DATA, limit)
                with task.start() as worker:
                    result = _relay(peer, worker, first, rest, lambda: _storage(DATA, limit), self.timeout)
            except Rejected as exc:
                result = json.dumps({"type": "error", "code": str(exc)}).encode() + b"\n"
            except Exception:
                result = b'{"type":"error","code":"worker_failed"}\n'
            finally:
                if task is not None:
                    try:
                        task.remove()
                    except Exception:
                        # Keep the reservation. Only recycling this container can
                        # recover a slot whose process tree could not be verified.
                        return
                    if result and result.startswith(b'{"type":"done"'):
                        try:
                            _storage(DATA, limit)
                        except Rejected:
                            result = b'{"type":"error","code":"storage"}\n'
                    with self.lock:
                        self.active.remove(key)
            try:
                peer.sendall(result + RELEASED)
            except OSError:
                pass


def _bridge(peer, source, sink):
    peer.settimeout(5)
    pending = [source, peer]
    while True:
        for incoming in select.select(pending, [], [])[0]:
            if incoming == source:
                data = os.read(source, 65536)
                if not data:
                    peer.shutdown(socket.SHUT_WR)
                    pending.remove(source)
                else:
                    peer.sendall(data)
            else:
                data = peer.recv(65536)
                if not data:
                    return
                view = memoryview(data)
                while view:
                    if not select.select([], [sink], [], 5)[1]:
                        raise TimeoutError("Controller stopped reading")
                    view = view[os.write(sink, view[:4096]):]


def run():
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as peer:
        for attempt in range(50):
            try:
                peer.connect(str(CONTROL))
                break
            except (FileNotFoundError, ConnectionRefusedError):
                if attempt == 49:
                    raise
                time.sleep(.1)
        peer.sendall(struct.pack("!I", int(os.getenv("TASI_WORKSPACE_GIB", "10"))))
        _bridge(peer, 0, 1)


def serve():
    import fcntl
    import resource

    plain_docker = os.getenv("TASI_CONTAINER_RUNTIME") == "runc"
    root_enabled = plain_docker and os.getenv("TASI_RUNC_ROOT") == "1"
    manager_uid = MANAGER_UID if root_enabled else 0
    run = CONTROL.parent.parent
    if (os.getpid() != 1 or not all(p.is_mount() and not p.is_symlink() for p in (DATA, TEMP, run))
            or any(p.stat().st_uid != 0 for p in (TEMP, run))
            or DATA.stat().st_uid not in ((0, MANAGER_UID) if plain_docker else (0,))):
        raise RuntimeError("Dedicated container and private session mounts required")
    os.umask(0o077)
    # Hold the lock for the lifetime of PID 1. Never attach the volume twice.
    metadata = DATA / ".manager"
    metadata.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(metadata, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        lock = os.open("owner.lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600, dir_fd=fd)
    finally:
        os.close(fd)
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    _directory(metadata, manager_uid, previous_uid=MANAGER_UID if plain_docker else 0)
    _directory(run, manager_uid)
    _directory(CONTROL.parent, manager_uid)
    if plain_docker and DATA.stat().st_uid != manager_uid:
        # Retain session groups on existing volumes when toggling root. A
        # capless UID 0 must only be able to traverse its own session directory.
        for path in DATA.iterdir():
            if re.fullmatch("[0-9a-f]{64}", path.name):
                _directory(path, manager_uid, path.lstat().st_gid, mode=0o710, previous_uid=MANAGER_UID)
    for root in (DATA, TEMP):
        _directory(root, manager_uid, gid=ACCESS_GROUP, mode=0o710, previous_uid=MANAGER_UID if plain_docker else 0)
    resource.setrlimit(resource.RLIMIT_NPROC, (128, 128))
    manager = Manager(root_enabled=root_enabled, isolated_root=plain_docker and os.getenv("TASI_RUNC_ROOT") == "2")
    slots = threading.BoundedSemaphore(manager.limit + 2)

    def handle(peer):
        try:
            manager.handle(peer)
        finally:
            slots.release()

    def stop(*_):
        raise SystemExit(0)  # Exiting PID 1 tears down the private PID namespace.

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(str(CONTROL))
        server.listen(manager.limit + 2)
        server.settimeout(.1)
        while True:
            while True:
                try:
                    if not os.waitpid(-1, os.WNOHANG)[0]:
                        break
                except ChildProcessError:
                    break
            try:
                peer, _ = server.accept()
            except socket.timeout:
                continue
            _, uid, _ = struct.unpack("3i", peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
            if uid != 0 or not slots.acquire(blocking=False):
                peer.close()
                continue
            threading.Thread(target=handle, args=(peer,), daemon=True).start()


def _run_worker(command):
    # -I excludes the mutable workspace and ignores user Python startup options.
    # Install the filter before loading the agent, packages, or any session input.
    import runpy
    sys.path.insert(0, "/opt/tasi")
    import disk_guard
    import guest_limits

    plain_docker = os.getenv("TASI_CONTAINER_RUNTIME") == "runc"
    legacy_root = plain_docker and command == "worker" and os.getenv("TASI_RUNC_ROOT") == "1"
    mapped_root = plain_docker and (command == "runc-root-probe" or (
        command == "worker" and os.getenv("TASI_RUNC_ROOT") == "2"
    ))
    if sys.platform != "linux" or (os.geteuid() == 0) != legacy_root or (command == "runc-root-probe" and not mapped_root):
        raise RuntimeError("Unexpected session worker identity")
    identity = guest_limits.container_identity() if plain_docker else guest_limits.verify_guest()
    if os.environ.get("TASI_KATA_NATIVE") == "1":
        if not os.statvfs("/opt/tasi/wheels").f_flag & os.ST_RDONLY:
            raise RuntimeError("Native package repository must be read-only")
    if command == "agent":
        import session_root
        session_root.enter_agent()
        # Re-exec as the nonzero UID to discard namespace setup capabilities.
        os.environ["TASI_AGENT_USER"] = "1"
        os.execv(WORKER[0], WORKER)
    if mapped_root:
        import session_root

        session_root.enter_runc_namespace()
        if command == "worker":
            session_root.enter(os.environ.pop("TASI_PACKAGE_DIR"), mapped_runc=True)
    disk_guard.install(runc_root=legacy_root or mapped_root,
                       deny_namespace_changes=plain_docker or os.environ.get("TASI_KATA_NATIVE") == "1"
                       or os.environ.get("TASI_AGENT_USER") == "1",
                       deny_mounts=plain_docker)
    if command in ("probe", "runc-root-probe"):
        print(json.dumps(identity))
        return
    if mapped_root:
        session_root.prepare_apt()
    elif "TASI_PACKAGE_DIR" in os.environ:
        import session_root
        session_root.enter(os.environ.pop("TASI_PACKAGE_DIR"))
    os.environ["TASI_SANDBOX_RESOURCES"] = json.dumps(guest_limits.allocation())
    runpy.run_module("src.agent.vm.worker", run_name="__main__")


def _snapshot_pins(session):
    if not re.fullmatch(r"[a-f0-9]{64}", session):
        raise ValueError("Invalid sandbox session reference")
    sys.path.insert(0, "/opt/tasi")
    from src.agent.vm.packages import _catalog, _resolve, package_pins

    selected = None
    with ExitStack() as stack:
        fd = None
        try:
            for name in (DATA, session, "work", ".deps"):
                fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                stack.callback(os.close, fd)
            marker = os.open(".tasi-installed.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            with os.fdopen(marker, "rb") as file:
                selected = package_pins(file)
        except FileNotFoundError:
            pass
    if selected:
        _resolve(_catalog(), selected)
    print(json.dumps(selected, separators=(",", ":")))


if __name__ == "__main__":
    if sys.argv[1:] == ["kill-session"]:
        _signal_session()
        raise SystemExit(0)
    if sys.argv[1:] in (["worker"], ["probe"], ["agent"], ["runc-root-probe"]):
        _run_worker(sys.argv[1])
        raise SystemExit(0)
    if sys.argv[1:] == ["native-probe"] and os.geteuid() != 0:
        with tempfile.TemporaryDirectory(dir="/tmp") as folder:
            work = Path(folder)
            subprocess.run(_native_command(work, work / "tmp", [*WORKER[:-1], "probe"]), check=True, timeout=10)
        raise SystemExit(0)
    if sys.platform != "linux" or os.geteuid() != 0:
        raise SystemExit("Use only inside the Linux user container")
    if sys.argv[1:] == ["run"]:
        run()
    elif len(sys.argv) == 3 and sys.argv[1] == "snapshot-pins":
        _snapshot_pins(sys.argv[2])
    elif len(sys.argv) == 1:
        serve()
    else:
        raise SystemExit("Expected 'run' or no arguments")
