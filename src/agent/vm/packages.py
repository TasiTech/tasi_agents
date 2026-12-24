"""Install administrator-pinned, offline wheels for *child* processes in one session."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import threading

from src.agent.tools.base_tool import BaseTool, ToolResult


_WHEELS = Path("/opt/tasi/wheels")
_ADMIN_UID = 0
_LOCK = threading.Lock()
_STATE = ".tasi-installed.json"
_IMAGE_SEED = Path("/usr/share/tasi-sandbox/python-pins.json")
_VERSION = r"[0-9][A-Za-z0-9_.!+]{0,63}"
_WHEEL = re.compile(
    r"([A-Za-z0-9][A-Za-z0-9_.]*)-(" + _VERSION + r")-(?:[0-9][A-Za-z0-9_.]*-)?"
    r"[A-Za-z0-9_.]+-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+\.whl"
)


def configure_child_python(root: Path):
    """Run after worker startup. Do not import workspace packages into the worker."""
    path = str(root.absolute() / ".deps")
    old = os.environ.get("PYTHONPATH", "").split(os.pathsep)
    os.environ["PYTHONPATH"] = os.pathsep.join([path, *(p for p in old if p and p != path)])


def _trusted_owner(path, info):
    if (os.environ.get("TASI_KATA_NATIVE") == "1" or os.environ.get("TASI_SESSION_ROOT")
            or os.environ.get("TASI_AGENT_USER") == "1"):
        # The supervisor checked the read-only bind before installing disk_guard.
        runtime = Path("/opt/tasi").stat()
        return info.st_uid == runtime.st_uid != os.geteuid()
    if os.environ.get("TASI_VM_NATIVE_ROOT") != "1":
        return info.st_uid == _ADMIN_UID
    # In the unprivileged user namespace the image owner may be unmapped.
    # Require the immutable worker root itself, never a writable workspace mount.
    root = Path("/").stat()
    return (info.st_dev == root.st_dev and info.st_uid == root.st_uid != os.geteuid()
            and bool(os.statvfs(path).f_flag & os.ST_RDONLY))


def _trusted(path: Path, directory=False):
    info = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if (not expected(info.st_mode) or path.is_junction()
            or (os.name == "posix" and (info.st_mode & 0o022 or not _trusted_owner(path, info)))):
        raise ValueError("Untrusted wheel repository entry")
    return info


def _canonical(name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9_.-]{0,94}[a-zA-Z0-9])?", name):
        raise ValueError("Invalid package name")
    return re.sub(r"[-_.]+", "-", name).lower()


def _catalog():
    manifest = _WHEELS / "manifest.json"
    try:
        _trusted(_WHEELS, directory=True)
        if _trusted(manifest).st_size > 512 * 1024:
            raise ValueError("Manifest too large")
    except FileNotFoundError:
        return {}
    raw = manifest.read_text(encoding="utf-8").strip()
    obj = json.loads(raw) if raw else {}
    if not isinstance(obj, dict) or set(obj) - {"packages"}:
        raise ValueError("Invalid manifest")
    packages = obj.get("packages", {})
    if not isinstance(packages, dict) or len(packages) > 128:
        raise ValueError("Invalid manifest")
    for package, versions in packages.items():
        if (_canonical(package) != package or not isinstance(versions, dict) or not versions
                or len(versions) > 32 or any(not re.fullmatch(_VERSION, version) for version in versions)):
            raise ValueError("Invalid manifest package")
    return packages


def _resolve(catalog, selected):
    """The entire dependency closure is enumerated by trusted data, never by pip."""
    wheels = {}
    for package, version in selected.items():
        entries = catalog[package][version]
        if not isinstance(entries, list) or not entries or len(entries) > 128:
            raise ValueError("Missing lock")
        root = False
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"file", "sha256"}:
                raise ValueError("Invalid wheel")
            name, digest = entry["file"], entry["sha256"]
            match = _WHEEL.fullmatch(name)
            if not match or len(name) > 255 or not re.fullmatch("[a-f0-9]{64}", digest):
                raise ValueError("Invalid wheel")
            dist = _canonical(match.group(1))
            if dist == package and match.group(2) == version:
                root = True
            pin = (name, digest)
            if wheels.setdefault(dist, pin) != pin or len(wheels) > 128:
                raise ValueError("Incompatible locks")
        if not root:
            raise ValueError("Missing primary wheel")
    lines = []
    total = 0
    for name, digest in sorted(wheels.values()):
        wheel = _WHEELS / name
        total += _trusted(wheel).st_size
        if total > 512 * 1024**2:
            raise ValueError("Wheel set too large")
        with wheel.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("Wheel checksum mismatch")
        lines.append(f"{wheel.as_uri()} --hash=sha256:{digest}")
    return lines


def verify_wheel_directory():
    """Reject incomplete or extra build inputs before approving the image."""
    catalog = _catalog()
    declared = {"manifest.json"}
    for package, versions in catalog.items():
        for version, entries in versions.items():
            _resolve(catalog, {package: version})
            declared.update(item["file"] for item in entries)
    if declared != {item.name for item in _WHEELS.iterdir()}:
        raise ValueError("The image must contain exactly the manifest and declared wheels")


def package_pins(stream):
    info = os.fstat(stream.fileno())
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("Invalid dependency record")
    data = stream.read(65537)
    if len(data) > 65536:
        raise ValueError("Invalid dependency record")
    selected = json.loads(data)
    if (not isinstance(selected, dict) or len(selected) > 128
            or any(_canonical(name) != name or not isinstance(version, str) or not re.fullmatch(_VERSION, version)
                   for name, version in selected.items())):
        raise ValueError("Invalid dependency record")
    return selected


def _prior(target: Path):
    if not os.path.lexists(target):
        return {}
    if target.is_symlink() or target.is_junction() or not target.is_dir():
        raise ValueError("Invalid session dependency directory")
    fd = os.open(target / _STATE, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(fd, "rb") as stream:
        return package_pins(stream)


def image_seed():
    if not os.path.lexists(_IMAGE_SEED):
        return {}
    _trusted(_IMAGE_SEED)
    with _IMAGE_SEED.open("rb") as stream:
        return package_pins(stream)


def verify_image_seed():
    _resolve(_catalog(), image_seed())


def restore_image_seed(root):
    if os.path.lexists(root / ".deps"):
        return
    selected = image_seed()
    if selected:
        _install_selected(root, _catalog(), selected)


def _install(root, catalog, package, version):
    selected = _prior(root / ".deps")
    selected[package] = version
    _install_selected(root, catalog, selected)


def _install_selected(root, catalog, selected):
    if not root.is_dir() or root.is_symlink() or root.is_junction():
        raise ValueError("Invalid session directory")
    target = root / ".deps"
    lock = _resolve(catalog, selected)
    # A failed installation must leave the previous working dependency set intact.
    with tempfile.TemporaryDirectory(dir=root, prefix=".wheel-install-") as temporary:
        stage = Path(temporary)
        requirements, site, old = stage / "wheels.txt", stage / "site", stage / "old"
        requirements.write_text("\n".join(lock) + "\n", encoding="ascii")
        env = {"HOME": temporary, "TMPDIR": temporary, "TEMP": temporary, "TMP": temporary,
               "PIP_CONFIG_FILE": os.devnull, "PATH": os.defpath}
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        subprocess.run(
            [sys.executable, "-I", "-B", "-m", "pip", "--isolated", "--disable-pip-version-check",
             "--no-input", "--no-cache-dir", "install", "--no-index", "--no-deps", "--ignore-installed",
             "--only-binary=:all:", "--require-hashes", "--no-compile", "--target", str(site),
             "--requirement", str(requirements)],
            cwd=temporary, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=120, check=True,
        )
        if site.is_symlink() or site.is_junction() or not site.is_dir():
            raise ValueError("Missing pip install target")
        with (site / _STATE).open("x", encoding="utf-8") as stream:
            json.dump(selected, stream, sort_keys=True)
        if target.exists():
            os.replace(target, old)
        try:
            os.replace(site, target)
        except OSError:
            if old.exists():
                os.replace(old, target)
            raise


class InstallPackageTool(BaseTool):
    name = "install_package"
    description = ("List administrator-approved offline Python packages with no arguments. "
                   "Install a listed package and version for this session's Python and shell commands.")
    parameters = {
        "type": "object",
        "properties": {
            "package": {"type": "string", "description": "Package name only. Omit to list available packages."},
            "version": {"type": "string", "description": "Exact approved version. Required if several are available."},
        },
        "additionalProperties": False,
    }

    def __init__(self, root: Path):
        self.root = root.absolute()

    async def execute(self, package=None, version=None, *, user_id=None, session_id=None, **unknown) -> ToolResult:
        # Workflow nodes supply these labels automatically. Only the fixed
        # session directory passed to the constructor determines the target.
        if unknown or (package is None and version is not None):
            return ToolResult(success=False, error="仅支持离线清单中的包名和精确版本。")
        return await asyncio.to_thread(self._execute, package, version)

    def _execute(self, package, version):
        try:
            with _LOCK:
                catalog = _catalog()
                if not catalog:
                    message = "当前镜像没有可用的离线软件包，请联系管理员。"
                    return (ToolResult(success=True, content=message) if package is None
                            else ToolResult(success=False, error=message))
                if package is None:
                    listing = {k: sorted(v) for k, v in catalog.items()}
                    return ToolResult(success=True, content=json.dumps(listing, sort_keys=True))
                name = _canonical(package)
                versions = catalog.get(name, {})
                if version is None and len(versions) == 1:
                    version = next(iter(versions))
                if not isinstance(version, str) or version not in versions:
                    return ToolResult(success=False, error="请从离线清单中选择已批准的包名和精确版本。")
                _install(self.root, catalog, name, version)
                return ToolResult(success=True, content=f"已为当前会话安装 {name}=={version}。")
        except subprocess.TimeoutExpired:
            return ToolResult(success=False, timed_out=True, error="离线安装超时。")
        except (OSError, KeyError, ValueError, TypeError, RecursionError, subprocess.SubprocessError):
            return ToolResult(success=False, error="离线安装失败，请检查管理员清单、依赖版本、哈希或会话磁盘配额。")
