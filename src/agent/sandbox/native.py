"""Native process boundaries: bubblewrap on Linux and Seatbelt on macOS.

Only the execution directory is writable. The host's home, application config,
other users' workspaces and IPC sockets are not exposed as runtime dependencies.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import sys
import sysconfig
from pathlib import Path
from .seccomp import available_library


def availability() -> dict:
    system = platform.system()
    program = "bwrap" if system == "Linux" else "sandbox-exec" if system == "Darwin" else None
    executable = shutil.which(program) if program else None
    seccomp_missing = system == "Linux" and executable and not available_library()
    return {
        "available": bool(executable) and not seccomp_missing,
        "platform": system,
        "backend": "bubblewrap" if system == "Linux" else "seatbelt" if system == "Darwin" else "unsupported",
        "message": ("Install libseccomp2 for the Linux syscall filter" if seccomp_missing else "" if executable else
                    "Install bubblewrap >= 0.8 and libseccomp2 on Linux; macOS requires sandbox-exec. Native Windows is unsupported; select Docker."),
    }


def environment(workspace: Path) -> dict[str, str]:
    home = workspace / ".home"
    temp = workspace / ".tmp"
    home.mkdir(exist_ok=True)
    temp.mkdir(exist_ok=True)
    # Never inherit API keys, Python startup hooks, loaders, proxy credentials,
    # package-manager config, or shell startup configuration from the server.
    return {
        "PATH": f"{workspace}/.venv/bin:{sys.prefix}/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        "HOME": str(home), "TMPDIR": str(temp), "TMP": str(temp), "TEMP": str(temp),
        "LANG": "C.UTF-8", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1",
        "XDG_CACHE_HOME": str(home / ".cache"),
        "UV_CACHE_DIR": str(home / ".cache" / "uv"),
        "PIP_CACHE_DIR": str(home / ".cache" / "pip"),
        "npm_config_cache": str(home / ".cache" / "npm"),
    }


def read_roots() -> list[Path]:
    roots = [Path(p) for p in ("/usr/bin", "/usr/sbin", "/usr/lib", "/usr/lib64", "/usr/share", "/usr/include",
                              "/usr/local/bin", "/usr/local/lib", "/usr/local/include", "/bin", "/sbin", "/lib", "/lib64", "/System", "/Library")]
    roots += [Path(value) for key, value in sysconfig.get_paths().items() if key in {"stdlib", "platstdlib", "purelib", "platlib"}]
    roots += [Path(sys.prefix) / "bin", Path(sys.prefix) / "pyvenv.cfg", Path(sys.executable).resolve().parent]
    roots += [Path(p) for p in ("/etc/ssl", "/etc/pki", "/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/ld.so.cache", "/etc/localtime")]
    result: list[Path] = []
    for root in roots:
        if root.exists() and root not in result:
            # Never grant an entire host root/home merely because Python is there.
            if root.resolve() in (Path("/"), Path.home(), Path("/home"), Path("/Users")):
                raise RuntimeError("Python runtime has an unsafe installation prefix")
            # Preserve /bin, /lib and /lib64 as mount destinations on merged-/usr
            # distributions: shells and ELF interpreters still use those names.
            result.append(root)
    return sorted(result, key=lambda p: (len(p.parts), str(p)))


def protected_paths() -> list[Path]:
    from src.agent.tools.workspace_paths import get_runtime_root, get_workspace_base_path
    app = get_runtime_root()
    paths = [app / "config", app / "data", *app.glob(".env*")]
    base = get_workspace_base_path()
    if base is not None:
        paths.append(base)
    return [path.resolve() for path in paths if path.exists()]


def build_command(command: list[str], workspace: Path, cwd: Path, network: bool, seccomp_fd: int | None = None) -> tuple[list[str], dict[str, str]]:
    status = availability()
    if not status["available"]:
        raise RuntimeError(status["message"])
    workspace = workspace.resolve()
    cwd.resolve().relative_to(workspace)
    env = environment(workspace)
    roots = read_roots()
    protected = protected_paths()
    if platform.system() == "Linux":
        args = [shutil.which("bwrap"), "--die-with-parent", "--new-session", "--unshare-user", "--unshare-pid",
                "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL"]
        if not network:
            args.append("--unshare-net")
        if seccomp_fd is not None:
            args += ["--seccomp", str(seccomp_fd)]
        for root in roots:
            args += ["--ro-bind", str(root), str(root)]
        # System prefixes may also contain this API's installation. Mask its
        # configuration and all user data before re-exposing just this workspace.
        masked_dirs = []
        hidden = set()
        for path in protected:
            for root in roots:
                if path.is_relative_to(root.resolve()):
                    hidden.add(root / path.relative_to(root.resolve()))
        for path in sorted(hidden, key=lambda p: len(p.parts)):
            if path.is_dir():
                args += ["--perms", "0755", "--tmpfs", str(path)]
                masked_dirs.append(path)
            else:
                args += ["--ro-bind", "/dev/null", str(path)]
        args += ["--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", "/run",
                 "--bind", str(workspace), str(workspace)]
        for path in masked_dirs:
            args += ["--remount-ro", str(path)]
        args += ["--chdir", str(cwd), "--clearenv"]
        for key, value in env.items():
            args += ["--setenv", key, value]
        return [*args, "--", *command], env

    # Seatbelt checks real paths, including symlink targets (/var -> /private/var).
    quote = lambda p: json.dumps(str(p), ensure_ascii=False)
    profile = ["(version 1)", "(deny default)", "(allow process-exec)", "(allow process-fork)",
               "(allow process-info* (target same-sandbox))", "(allow signal (target same-sandbox))",
               "(allow sysctl-read)", "(allow file-read-metadata)",
               '(allow mach-lookup (global-name "com.apple.system.logger"))']
    for root in [*roots, workspace, Path("/dev")]:
        profile.append(f"(allow file-read* (subpath {quote(root)}))")
    for path in protected:
        if workspace.is_relative_to(path):
            profile.append(f"(deny file-read-data (require-all (subpath {quote(path)}) (require-not (subpath {quote(workspace)}))))")
        else:
            profile.append(f"(deny file-read-data (subpath {quote(path)}))")
    profile += [f"(allow file-write* (subpath {quote(workspace)}))", '(allow file-write-data (literal "/dev/null"))']
    if network:
        # Permit IP networking without opening host Unix-domain sockets such as
        # the Docker socket. File-read permissions alone do not fence sockets.
        profile += ['(allow network-outbound (remote ip "*:*"))',
                    '(allow network-inbound (local ip "*:*"))', '(allow network-bind (local ip "*:*"))',
                    '(allow mach-lookup (global-name "com.apple.system.DirectoryService.libinfo_v1") '
                    '(global-name "com.apple.mDNSResponder") (global-name "com.apple.SystemConfiguration.configd"))']
    return [shutil.which("sandbox-exec"), "-p", "\n".join(profile), *command], env
