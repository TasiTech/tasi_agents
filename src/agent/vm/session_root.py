"""Writable package environments for sessions mapped to distinct unprivileged UIDs."""
import ctypes
import errno
import os
from pathlib import Path
import shutil
import stat
import subprocess


def _call(name, *args):
    libc = ctypes.CDLL(None, use_errno=True)
    if getattr(libc, name)(*args) != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), name)


def _mount(source, dest, kind=None, flags=0, options=None):
    _call("mount", os.fsencode(source), os.fsencode(dest), kind, ctypes.c_ulong(flags), options)


def _map_user(root, *, runc=False):
    uid, gid = os.geteuid(), os.getegid()
    if not 10000 < uid < 65533 or uid != gid:
        raise RuntimeError("A dedicated unprivileged session identity is required")
    flags = 0x10000000 | 0x00020000  # NEWUSER, NEWNS
    if runc:
        flags |= 0x20000000 | 0x08000000  # NEWPID, NEWIPC
    _call("unshare", flags)
    Path("/proc/self/setgroups").write_text("deny")
    inside = 0 if root else uid
    for name, value in (("uid", uid), ("gid", gid)):
        Path(f"/proc/self/{name}_map").write_text(f"{inside} {value} 1\n")
    if os.geteuid() != inside or os.getegid() != inside:
        raise RuntimeError("Session user mapping failed")
    _mount("none", "/", flags=16384 | 262144)  # recursive private


def enter_runc_namespace():
    _map_user(True, runc=True)
    child = os.fork()
    if child:
        _, status = os.waitpid(child, 0)
        code = os.waitstatus_to_exitcode(status)
        os._exit(code if code >= 0 else 128 - code)

    # Prefer a process-only view. Older kernels may support a private
    # procfs without the subset option. Neither branch uses the outer procfs.
    try:
        _mount("proc", "/proc", b"proc", 2 | 4 | 8, b"subset=pid")
    except OSError as exc:
        if exc.errno not in (errno.EINVAL, errno.EOPNOTSUPP):
            raise
        _mount("proc", "/proc", b"proc", 2 | 4 | 8)
    if os.getpid() != 1 or os.readlink("/proc/self") != "1":
        raise RuntimeError("The root worker requires a private process namespace")
    _mount("tmpfs", "/dev/shm", b"tmpfs", 2 | 4 | 8, b"mode=1777,size=64m")
    if Path("/dev/mqueue").is_dir():
        _mount("tmpfs", "/dev/mqueue", b"tmpfs", 2 | 4 | 8, b"mode=0555,size=64k")


def _session_workspace(home: Path):
    """Bind the manager-selected cwd inside this turn's private mount namespace."""
    work = Path.cwd()
    skills = os.environ.pop("TASI_SKILLS_SOURCE", None)
    if work.parent.parent != Path("/sessions") or work.name != "work" or work.stat().st_uid != os.geteuid():
        raise RuntimeError("Expected the current session's work directory")
    target = home / "workspace"
    target.mkdir(mode=0o700, exist_ok=True)
    for dest in (target, Path("/workspace")):
        if dest.is_symlink() or not dest.is_dir():
            raise RuntimeError("Invalid workspace mount point")
        _mount(work, dest, flags=4096)  # MS_BIND, never include nested mounts
        if skills:
            # Both home/workspace and its legacy alias need the same private
            # submount. A non-recursive workspace bind does not copy mounts.
            target_skills = dest / ".skills"
            if target_skills.is_symlink() or not target_skills.is_dir():
                raise RuntimeError("Invalid skill mount point")
            _mount(skills, target_skills, flags=4096)
            _mount("none", target_skills, flags=4096 | 32 | 1 | 2 | 4)  # bind, remount, ro, nosuid, nodev
    os.chdir(target)
    os.environ.update(HOME=str(home), PWD=str(target))


def enter_agent():
    """Give the distinct session UID a name without editing the image or another turn."""
    _map_user(False)
    uid = os.geteuid()
    # Keep the existing per-session home and its installed user packages.
    saved = Path.cwd() / ".home"
    saved.mkdir(mode=0o700, exist_ok=True)
    if saved.is_symlink() or saved.stat().st_uid != uid:
        raise RuntimeError("Invalid session home")
    _mount("tmpfs", "/home", b"tmpfs", 2 | 4, b"mode=755,size=1m")
    home = Path("/home/agent")
    home.mkdir(mode=0o700)
    _mount(saved, home, flags=4096)
    _session_workspace(home)
    tmp = Path(os.environ["TMPDIR"])
    for name, line in (
        ("passwd", f"agent:x:{uid}:{uid}:agent:{os.environ['HOME']}:/bin/sh"),
        ("group", f"agent:x:{uid}:"),
    ):
        target = Path("/etc") / name
        rows = target.read_text().splitlines()
        kept = [s for s in rows if not s.startswith("agent:") and s.split(":")[2:3] != [str(uid)]]
        local = tmp / name
        local.write_text("\n".join([*kept, line, ""]))
        _mount(local, target, flags=4096)
    _mount("tmpfs", "/tmp", b"tmpfs", 2 | 4, b"mode=1777,size=256m")
    tmp.mkdir(mode=0o700, parents=True)


def _copy_readable(source, dest):
    """Copy public package metadata only, never special files or inaccessible entries."""
    dest.mkdir(mode=0o755, exist_ok=True)
    if not os.access(source, os.R_OK | os.X_OK):
        return
    with os.scandir(source) as entries:
        for entry in entries:
            target = dest / entry.name
            mode = entry.stat(follow_symlinks=False).st_mode
            if stat.S_ISDIR(mode):
                _copy_readable(entry.path, target)
            elif stat.S_ISLNK(mode):
                target.symlink_to(os.readlink(entry.path))
            elif stat.S_ISREG(mode) and os.access(entry.path, os.R_OK):
                shutil.copy(entry.path, target)


def _seed(folder):
    # The base image belongs to the unmapped supervisor UID. Create writable
    # directories in the upper layer without duplicating its binaries.
    upper = folder / "upper"
    for root, dirs, _ in os.walk("/usr"):
        if Path(root).name in {"site-packages", "node_modules"}:
            dirs.clear()
        (upper / Path(root).relative_to("/usr")).mkdir(mode=0o755, parents=True, exist_ok=True)
    for name in ("etc", "var"):
        _copy_readable("/" + name, folder / name)
    apt = folder / "etc/apt/apt.conf.d"
    if apt.is_dir():
        # There is only one UID inside this namespace. APT cannot drop to _apt.
        (apt / "99tasi").write_text(
            'APT::Sandbox::User "root";\nAcquire::Retries "2";\nDPkg::Lock::Timeout "60";\n'
        )


def _apt_space(folder):
    # APT refuses even a local .deb when seccomp blocks statvfs. Give just
    # its downloader the configured quota instead of the backing disk size.
    # The kernel filter and the manager's actual storage checks stay active.
    lib = Path("/opt/tasi/tasi-apt-space.so")
    if not lib.is_file() or not all(Path("/usr/bin", name).exists() for name in ("apt-get", "ld.so")):
        return
    for command in ("apt", "apt-get"):
        wrapper = folder / command
        lock = f"/usr/bin/flock -o -w 60 {folder / 'apt.lock'} " if Path("/usr/bin/flock").is_file() else ""
        wrapper.write_text(f'#!/bin/sh\nexec {lock}/usr/bin/ld.so --preload {lib} /usr/bin/{command} "$@"\n')
        wrapper.chmod(0o755)


def enter(folder, *, mapped_runc=False):
    """Set up the workspace and the session's package filesystem."""
    if not mapped_runc:
        _map_user(True)
    old = os.umask(0o022)
    try:
        # Hide other turns' scratch directories and give package maintainer
        # scripts their conventional /tmp, including scripts ignoring TMPDIR.
        _mount("tmpfs", "/tmp", b"tmpfs", 2 | 4, b"mode=1777,size=256m")
        base = Path(os.environ["TMPDIR"]) / "system"
        base.mkdir(mode=0o700, parents=True)
        # VirtioFS cannot be an overlay upper. Keep package writes in guest
        # RAM, with a separate archive on the per-session volume between runs.
        size = min(2048, int(os.environ["TASI_MEMORY_MIB"]) // 2)
        _mount("tmpfs", base, b"tmpfs", 2 | 4, f"mode=700,size={size}m".encode())
        (base / "work").mkdir()
        archive = Path(folder) / "packages.tar"
        if archive.exists():
            subprocess.run(["/usr/bin/tar", "--no-same-owner", "-xf", archive, "-C", base],
                           check=True, timeout=60)
        else:
            _seed(base)
        if (base / "upper").is_symlink() or not (base / "upper").is_dir():
            raise RuntimeError("Invalid package filesystem")
        (base / "root").mkdir(mode=0o700)
        options = f"lowerdir=/usr,upperdir={base}/upper,workdir={base}/work,userxattr,index=off"
        try:
            _mount("overlay", "/usr", b"overlay", 2 | 4, os.fsencode(options))
        except OSError as exc:
            if not mapped_runc or exc.errno not in (errno.EPERM, errno.EINVAL, errno.ENODEV, errno.EOPNOTSUPP):
                raise
            # Older kernels may support isolated namespaces but not overlayfs
            # within them. Keep the workspace writable for venvs and npm.
            _mount(base / "root", "/root", flags=4096)
            _session_workspace(Path("/root"))
            return
        for name in ("etc", "var", "root"):
            if (base / name).is_symlink() or not (base / name).is_dir():
                raise RuntimeError("Invalid package filesystem")
            _mount(base / name, "/" + name, flags=4096)
        _session_workspace(Path("/root"))
        if not mapped_runc:
            _apt_space(base)
        os.environ.update(PATH=f"{base}:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                          DEBIAN_FRONTEND="noninteractive", PIP_ROOT_USER_ACTION="ignore",
                          PIP_NO_CACHE_DIR="1", TASI_SESSION_ROOT=str(folder))
    finally:
        os.umask(old)


def prepare_apt():
    if "TASI_SESSION_ROOT" in os.environ:
        _apt_space(Path(os.environ["TMPDIR"]) / "system")


def checkpoint():
    # Run as the session user, never in the supervisor. Do not include work,
    # credentials from HOME, guest mounts or package download caches.
    folder = Path(os.environ["TASI_SESSION_ROOT"])
    base = Path(os.environ["TMPDIR"]) / "system"
    pending = folder / "packages.tmp"
    with pending.open("wb") as out:
        subprocess.run(["/usr/bin/tar", "--one-file-system", "--exclude=var/cache/apt/archives/*.deb",
                        "--exclude=var/log/*", "-cf", "-", "upper", "etc", "var"],
                       cwd=base, stdout=out, check=True, timeout=60)
    pending.replace(folder / "packages.tar")
