"""Prepare offline guest media and install only on a fresh KVM template builder."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import stat
import subprocess
import sys


HERE = Path(__file__).resolve().parent
SERVICE = "tasi-vm-guest.service"
FSTAB = "/dev/vdb /var/lib/tasi-guest ext4 defaults,nodev,nosuid 0 2"
ROOTFS = "/opt/tasi-vm/rootfs"
ROOTFS_FSTAB = f"{ROOTFS}.squashfs {ROOTFS} squashfs loop,ro,nodev,nosuid 0 0"
DOCKER = ("/usr/bin/docker", "--host", "unix:///var/run/docker.sock")


def bundle(output: Path) -> None:
    """Copy an explicit file list, never copy the source tree or local settings."""
    files = [HERE / "prepare_guest.py", HERE / SERVICE,
             HERE.parents[1] / "src/agent/vm/guest.py", HERE.parents[1] / "src/agent/vm/skill_mount.py"]
    contents = {path.name: path.read_text(encoding="utf-8") for path in files}
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, body in contents.items():
        (output / name).write_bytes(body.encode("utf-8"))


def verify(archive, digest: str) -> None:
    if not re.fullmatch("[a-fA-F0-9]{64}", digest):
        raise ValueError("需要 64 位十六进制的 SHA-256 摘要")
    if not stat.S_ISREG(os.fstat(archive.fileno()).st_mode):
        raise ValueError("镜像归档必须为普通文件")
    if hashlib.file_digest(archive, "sha256").hexdigest() != digest.lower():
        raise ValueError("运行镜像归档的 SHA-256 不匹配")
    archive.seek(0)


def _run(*args, stdin=None) -> str:
    return subprocess.run(
        args, stdin=stdin if stdin is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, text=True,
        env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8"},
        timeout=900 if stdin is not None else 20,
    ).stdout.strip()


def _builder(archive):
    if (sys.platform != "linux" or platform.machine() != "x86_64" or os.geteuid() != 0
            or not hasattr(socket, "AF_VSOCK") or _run("/usr/bin/systemd-detect-virt", "--vm") != "kvm"):
        raise RuntimeError("仅允许在具备 vsock 的独立 x86_64 KVM 构建虚拟机内运行")
    if not (os.fstatvfs(archive.fileno()).f_flag & os.ST_RDONLY):
        raise RuntimeError("请从只读介质加载镜像，禁止将归档写入模板系统盘")


def _clean(paths: Path, *, docker=True):
    """Reject user volumes and previously initialized systems. Never attempt cleanup."""
    if not (paths / "sys/class/block/vda").exists() or (paths / "sys/firmware/efi").exists():
        raise RuntimeError("构建机必须从 BIOS 引导的 virtio 系统盘启动")
    if (any((paths / "sys/class/block").glob("vd[b-z]*"))
            or any(os.path.lexists(paths / name) for name in (
                "dev/vdb", "dev/disk/by-label/TASI_DATA", "var/lib/tasi-guest", "etc/tasi-vm-guest.conf",
                "etc/systemd/system/" + SERVICE, "opt/tasi-vm", "etc/tasi-node", "var/lib/tasi-node",
            ))):
        raise RuntimeError("发现用户数据盘、现有部署或其他 virtio 磁盘，请重新创建干净的构建机")
    fstab = paths / "etc/fstab"
    if not fstab.is_file() or fstab.is_symlink():
        raise RuntimeError("需要普通的 /etc/fstab 文件")
    for line in fstab.read_text(encoding="utf-8").splitlines():
        fields = line.partition("#")[0].split()
        if fields and (fields[0].startswith("/dev/vdb") or fields[0] == "LABEL=TASI_DATA"
                       or "/var/lib/tasi-guest" in fields or ROOTFS in fields):
            raise RuntimeError("发现已配置的数据卷，请核对构建环境")
    if docker and (_run(*DOCKER, "ps", "--all", "--quiet") or _run(*DOCKER, "volume", "ls", "--quiet")
            or _run(*DOCKER, "image", "ls", "--all", "--quiet")):
        raise RuntimeError("构建机的 Docker 中已有资源，请使用全新的模板")


def _import_image(archive) -> str:
    _run(*DOCKER, "image", "load", "--quiet", stdin=archive)
    images = set(_run(*DOCKER, "image", "ls", "--quiet", "--no-trunc").splitlines())
    if len(images) != 1:
        raise RuntimeError("归档必须只包含一个镜像")
    image = images.pop()
    if not re.fullmatch("sha256:[a-f0-9]{64}", image):
        raise RuntimeError("未能获取镜像完整 ID")
    metadata = json.loads(_run(*DOCKER, "image", "inspect", "--format", "{{json .}}", image))
    if (metadata["Id"] != image or metadata["Os"] != "linux" or metadata["Architecture"] != "amd64"
            or metadata["Config"].get("Volumes")):
        raise RuntimeError("运行镜像必须为不含隐式挂载卷的 linux/amd64 镜像")
    return image


def _write(path: Path, contents: str, mode: int) -> None:
    with path.open("xb") as stream:
        stream.write(contents.encode("utf-8"))
    path.chmod(mode)


def _check_native(archive):
    if archive.read(4) != b"hsqs":
        raise RuntimeError("原生 worker 需要独立的 SquashFS 根文件系统")
    archive.seek(0)
    options = _run("/usr/bin/bwrap", "--help")
    if not all(flag in options for flag in ("--disable-userns", "--unshare-cgroup", "--size")):
        raise RuntimeError("bubblewrap 需要支持用户命名空间限制和临时目录限额")
    _run("/usr/bin/systemd-run", "--version")


def install(archive, digest: str, sessions: int, timeout: int, *, backend="docker",
            native_archive=None, native_digest=None) -> str:
    if not 1 <= sessions <= 64 or not 1 <= timeout <= 86400:
        raise ValueError("会话数应在 1 到 64 之间，运行超时应在 1 到 86400 秒之间")
    guest = (HERE / "guest.py").read_text(encoding="utf-8")
    skills = (HERE / "skill_mount.py").read_text(encoding="utf-8")
    unit = (HERE / SERVICE).read_text(encoding="utf-8")
    compile(guest, "guest.py", "exec")
    compile(skills, "skill_mount.py", "exec")
    if backend not in ("docker", "native", "both"):
        raise ValueError("未知的会话后端")
    if backend == "both":
        if native_archive is None or not native_digest:
            raise ValueError("双后端模板需要额外的原生归档和 SHA-256")
        verify(native_archive, native_digest)
        _builder(native_archive)
    elif native_archive is not None or native_digest is not None:
        raise ValueError("只有双后端模板可指定第二份归档")
    if backend == "native":
        native_archive, native_digest = archive, digest
    verify(archive, digest)
    _builder(archive)
    _clean(Path("/"), docker=backend != "native")
    if native_archive is not None:
        _check_native(native_archive)
    image = _import_image(archive) if backend != "native" else ""
    _configure(Path("/"), image, sessions, timeout, guest, unit, skills, native_archive, native_digest)
    _run("/usr/bin/systemctl", "--no-reload", "enable", SERVICE)
    return image or "squashfs:" + digest


def _configure(root, image, sessions, timeout, guest, unit, skills, native_archive=None, native_digest=None):
    (root / "var/lib/tasi-guest").mkdir(mode=0o700)
    (root / "opt/tasi-vm").mkdir(mode=0o755)
    config = f"TASI_VM_GUEST_IMAGE={image}\n" if image else ""
    mounts = FSTAB + "\n"
    if native_archive is not None:
        (root / "opt/tasi-vm").chmod(0o755)
        (root / "opt/tasi-vm/rootfs").mkdir(mode=0o755)
        path = root / "opt/tasi-vm/rootfs.squashfs"
        with path.open("x+b") as stream:
            shutil.copyfileobj(native_archive, stream, length=1024 * 1024)
            stream.seek(0)
            verify(stream, native_digest)
        path.chmod(0o400)
        config += f"TASI_VM_GUEST_BACKEND={'both' if image else 'native'}\n"
        mounts += ROOTFS_FSTAB + "\n"
        unit = unit.replace("[Unit]\n", f"[Unit]\nRequiresMountsFor={ROOTFS}\n"
                           f"ConditionPathIsMountPoint={ROOTFS}\n")
        if not image:
            unit = unit.replace("Requires=docker.service\n", "").replace("After=docker.service\n", "")
    _write(root / "opt/tasi-vm/guest.py", guest, 0o644)
    _write(root / "opt/tasi-vm/skill_mount.py", skills, 0o644)
    _write(root / "etc/systemd/system" / SERVICE, unit, 0o644)
    _write(root / "etc/tasi-vm-guest.conf", config +
           f"TASI_VM_GUEST_SESSIONS={sessions}\nTASI_VM_GUEST_TIMEOUT={timeout}\n", 0o600)
    with (root / "etc/fstab").open("ab") as stream:
        stream.write(("\n" + mounts).encode("ascii"))


def main():
    parser = argparse.ArgumentParser(description="TASI 离线虚拟机模板准备工具")
    commands = parser.add_subparsers(dest="action", required=True)
    output = commands.add_parser("bundle", help="在仓库中生成最小化离线构建目录")
    output.add_argument("--output", type=Path, required=True)
    check = commands.add_parser("verify", help="只校验归档摘要")
    build = commands.add_parser("install", help="在全新离线 KVM 构建机内安装")
    for cmd in (check, build):
        cmd.add_argument("--archive", type=Path, required=True)
        cmd.add_argument("--sha256", required=True)
    build.add_argument("--confirm-clean-build-vm", required=True, action="store_true",
                       help="确认当前系统为全新专用构建机，未接入任何用户数据盘")
    build.add_argument("--sessions", type=int, default=2)
    build.add_argument("--timeout", type=int, default=1800)
    build.add_argument("--backend", choices=("docker", "native", "both"), default="docker")
    build.add_argument("--native-archive", type=Path, help="双后端模板的第二份归档（SquashFS）")
    build.add_argument("--native-sha256", help="双后端模板的第二份归档摘要")
    args = parser.parse_args()
    try:
        if args.action == "bundle":
            bundle(args.output)
            print("离线脚本已生成，请另行加入管理员审核的镜像归档")
            return
        with args.archive.open("rb") as archive:
            if args.action == "verify":
                verify(archive, args.sha256)
                print("镜像归档的 SHA-256 已核对")
                return
            if args.native_archive:
                with args.native_archive.open("rb") as native:
                    image = install(archive, args.sha256, args.sessions, args.timeout,
                                    backend=args.backend, native_archive=native, native_digest=args.native_sha256)
            else:
                image = install(archive, args.sha256, args.sessions, args.timeout, backend=args.backend,
                                native_digest=args.native_sha256)
            print("会话服务已设置开机启动，后端和已核验的主归档", args.backend, image)
    except (ValueError, RuntimeError, OSError, KeyError, SyntaxError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"准备失败，{exc}\n")


if __name__ == "__main__":
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    main()
