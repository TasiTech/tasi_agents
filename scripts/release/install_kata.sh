#!/bin/bash
# TASI Docker host installer. Do not run inside the API or a session container.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin:/usr/local/bin
if ! /usr/bin/python3 -I -B -c 'import sys; sys.exit(sys.version_info < (3, 6))' 2>/dev/null; then
  echo "Kata packaging and installation require /usr/bin/python3 (Python 3.6 or later)." >&2
  exit 1
fi
exec /usr/bin/python3 -I -B - "$0" "$@" <<'PYTHON'
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid

VERSION = "4.4.0"
ARCHIVE = "kata-go-static-%s-amd64.tar.zst" % VERSION
SHA256 = "240723fd052e538acf2c95a0126abda77d41078702a65783ebc2967f4829a0d6"
URL = "https://github.com/kata-containers/kata-containers/releases/download/%s/%s" % (VERSION, ARCHIVE)
ARM64_SHA256 = "904e09007f439c6619d9122cd25057d04db61a1b6805a728295c4f02813fb1a4"
VENDOR_ROOT = Path("/opt/kata")
ROOT = VENDOR_ROOT
SYSTEM_CONFIG = Path("/etc/kata-containers/configuration.toml")
SHIM = "containerd-shim-kata-v2"
LINK = Path("/usr/local/bin") / SHIM
CONTROLLER = "tasi-execution-controller"
RUNTIME = "io.containerd.kata.v2"
DOCKER = ["/usr/bin/docker", "--host", "unix:///var/run/docker.sock"]
ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin:/usr/local/bin", "HOME": "/nonexistent", "LANG": "C"}


def fail(message):
    raise SystemExit("错误： " + message)


def run(command, timeout=60):
    result = subprocess.run(command, env=ENV, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            encoding="utf-8", timeout=timeout, check=True)
    return result.stdout.strip()


def docker(*args, timeout=60):
    return run(DOCKER + list(args), timeout)


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def trusted_directory(path):
    for item in (path, *path.parents):
        info = item.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid or info.st_mode & 0o022:
            fail("需要 root 管理且其他用户不可写的目录 %s" % item)


def host_platform():
    machine = os.uname().machine if sys.platform == "linux" else ""
    if machine in ("aarch64", "arm64"):
        return "linux/arm64"
    if machine == "x86_64":
        return "linux/amd64"
    fail("此安装程序适用于 Linux x86_64 和 ARM64。")


def host_check():
    host_platform()
    if Path("/.dockerenv").exists() or Path("/run/.containerenv").exists():
        fail("请在运行 Docker 的宿主机执行，不能在容器内安装。")
    if os.geteuid() != 0:
        fail("需要宿主机管理员权限。请在原命令前加 sudo 并保留原参数。")
    if not Path("/dev/kvm").is_char_device():
        fail("未找到 /dev/kvm。请启用硬件虚拟化并加载 KVM。")
    import fcntl
    with open("/dev/kvm", "rb+", buffering=0) as dev:
        if fcntl.ioctl(dev, 0xAE00) != 12:  # KVM_GET_API_VERSION
            fail("KVM API 不兼容。")
    if not Path("/var/run/docker.sock").is_socket():
        fail("请先启动本机 Docker Engine。")
    info = json.loads(docker("info", "--format", "{{json .}}"))
    if (info.get("OSType") != "linux" or info.get("CgroupVersion") not in ("1", "2")
            or info.get("CgroupDriver") in (None, "", "none")
            or not all(info.get(k) for k in ("CpuCfsQuota", "MemoryLimit", "PidsLimit"))):
        fail("Docker 需要可用的 CPU、内存和进程数控制器。")
    print("KVM 和 Docker 检查通过，Docker", info.get("ServerVersion"))
    return info


def kata_runtime_installed(info):
    return bool(shutil.which(SHIM, path=ENV["PATH"]) or RUNTIME in (info.get("Runtimes") or {}))


def check_pidfd():
    # The bundled virtiofsd checks the parent lifetime with pidfd_open before
    # forking into its isolated namespaces. Use the syscall on Python 3.6 too.
    import ctypes
    syscall = ctypes.CDLL(None, use_errno=True).syscall
    syscall.argtypes = [ctypes.c_long]
    syscall.restype = ctypes.c_long
    fd = syscall(434, os.getpid(), 0)  # Linux amd64 and arm64: pidfd_open
    if fd < 0:
        error = ctypes.get_errno()
        if error == errno.ENOSYS:
            fail("宿主机的 pidfd_open 不可用。包内 virtiofsd 1.14.0 需要支持此接口的宿主内核，请检查内核版本和系统调用限制。")
        fail("宿主机 pidfd_open 检查失败：%s" % os.strerror(error))
    os.close(fd)


def release_media(platform):
    if platform == "linux/arm64":
        name = "kata-go-static-%s-arm64.tar.zst" % VERSION
        return name, ARM64_SHA256, URL.rsplit("/", 1)[0] + "/" + name
    return ARCHIVE, SHA256, URL


def download(path, local, media=None, *, resume=False):
    name, checksum, url = media or release_media("linux/amd64")
    if local is not None:
        if not local.is_file():
            fail("未找到本地安装包 %s" % local)
        print("读取离线包", local)
        shutil.copyfile(local, path)
    else:
        if not shutil.which("curl", path=ENV["PATH"]):
            fail("需要 curl，请先安装 curl 和 ca-certificates，或指定 --archive。")
        print("下载官方安装包", name, flush=True)
        resume_args = ["--continue-at", "-"] if resume else []
        run(["curl", "-q", "--proto", "=https", "--proto-redir", "=https", "--fail", *resume_args,
             "--location", "--retry", "2", "--connect-timeout", "20", "--max-time", "1800",
             "--show-error", "--progress-bar", "--output", str(path), url], timeout=5600)
    if digest(path) != checksum:
        if resume:
            path.unlink()
        fail("SHA-256 校验不匹配，已停止，未解压安装包。")
    print("官方安装包 SHA-256 校验通过。")


def stage_archive(destination, archive, archive_dir, media=None):
    media = media or release_media("linux/amd64")
    if archive_dir is None:
        download(destination, archive, media)
        return

    import fcntl

    archive_dir.mkdir(parents=True, exist_ok=True)
    name = media[0]
    cached = archive_dir / name
    lock = archive_dir / (name + ".lock")
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            fail("Kata 缓存锁必须是普通文件。")
        fcntl.flock(fd, fcntl.LOCK_EX)
        if cached.is_symlink():
            fail("Kata 离线归档不能是符号链接。")
        if not cached.exists():
            candidate = archive_dir / ("." + name + ".part")
            if candidate.is_symlink() or (candidate.exists() and not candidate.is_file()):
                fail("Kata 下载缓存必须是普通文件。")
            if not candidate.exists() or digest(candidate) != media[1]:
                download(candidate, None, media, resume=True)
            candidate.replace(cached)
        download(destination, cached, media)
    finally:
        os.close(fd)


def unpack(archive, stage):
    flags = ["--no-same-owner", "--no-same-permissions"]
    if shutil.which("zstd", path=ENV["PATH"]):
        run(["tar", "--use-compress-program=zstd", *flags, "-xf", str(archive), "-C", str(stage)], timeout=600)
        return

    # Minimal Ubuntu hosts often ship libzstd with apt but no zstd executable.
    # Stream the already SHA-256-verified release without fetching packages.
    import ctypes as ct

    class Buffer(ct.Structure):
        _fields_ = [("data", ct.c_void_p), ("size", ct.c_size_t), ("pos", ct.c_size_t)]

    try:
        lib = ct.CDLL("libzstd.so.1")
    except OSError:
        fail("需要 zstd 命令或 libzstd.so.1，请随宿主机离线依赖一起准备。")
    lib.ZSTD_createDStream.restype = ct.c_void_p
    lib.ZSTD_initDStream.argtypes = lib.ZSTD_freeDStream.argtypes = [ct.c_void_p]
    lib.ZSTD_decompressStream.argtypes = [ct.c_void_p, ct.POINTER(Buffer), ct.POINTER(Buffer)]
    lib.ZSTD_isError.argtypes = [ct.c_size_t]
    lib.ZSTD_initDStream.restype = lib.ZSTD_decompressStream.restype = ct.c_size_t
    stream = lib.ZSTD_createDStream()
    if not stream:
        fail("无法创建 zstd 解压器。")
    try:
        if lib.ZSTD_isError(lib.ZSTD_initDStream(stream)):
            fail("无法初始化 zstd 解压器。")
        src, dst = ct.create_string_buffer(1024 * 1024), ct.create_string_buffer(1024 * 1024)
        remaining = 1
        with archive.open("rb") as source, subprocess.Popen(
            ["tar", *flags, "--ignore-zeros", "-xf", "-", "-C", str(stage)], env=ENV, stdin=subprocess.PIPE
        ) as tar:
            with tar.stdin as output:
                for size in iter(lambda: source.readinto(src), 0):
                    block = Buffer(ct.addressof(src), size, 0)
                    while block.pos < size:
                        chunk = Buffer(ct.addressof(dst), len(dst), 0)
                        remaining = lib.ZSTD_decompressStream(stream, ct.byref(chunk), ct.byref(block))
                        if lib.ZSTD_isError(remaining):
                            fail("Kata 归档解压失败。")
                        output.write(dst.raw[:chunk.pos])
            if tar.wait(timeout=600) or remaining:
                fail("Kata 归档解压不完整。")
    finally:
        lib.ZSTD_freeDStream(stream)


def install(args, info):
    platform = host_platform()
    media = release_media(platform)
    archive_name, checksum, _ = media
    target = ROOT / "bin" / SHIM
    if kata_runtime_installed(info):
        if args.tasi_profile and not (ROOT / ".tasi-qemu-profile").is_file():
            fail("已有 Kata 运行时。为避免覆盖，请先使用 --check 验收。")
        print("发现现有运行时，跳过安装，保留原配置。")
        return
    for directory in (ROOT.parent, LINK.parent):
        if not os.path.lexists(directory):
            trusted_directory(directory.parent)
            directory.mkdir(mode=0o755)
        trusted_directory(directory)
    if os.path.lexists(LINK):
        fail("已有同名文件或异常链接，请先检查 %s" % LINK)
    if os.path.lexists(ROOT):
        trusted_directory(ROOT)
        marker = ROOT / ".tasi-install"
        if (not marker.is_file() or marker.read_text().strip() != checksum
                or not os.access(target, os.X_OK) or
                (args.tasi_profile and not (ROOT / ".tasi-qemu-profile").is_file())):
            fail("已有 /opt/kata，未改动。请检查现有安装及 Docker 运行时路径。")
    else:
        if args.tasi_profile and os.path.lexists(SYSTEM_CONFIG):
            fail("已有系统配置，拒绝覆盖。请先检查 %s" % SYSTEM_CONFIG)
        if not shutil.which("tar", path=ENV["PATH"]):
            fail("宿主机缺少 tar。")
        local = args.archive
        if local is None:
            bundled = Path(sys.argv[1]).resolve().with_name(archive_name)
            if bundled.is_file():
                local = bundled
        with tempfile.TemporaryDirectory(prefix=".tasi-kata-", dir=str(ROOT.parent)) as tmp:
            stage = Path(tmp)
            archive = stage / archive_name
            download(archive, local, media)
            unpack(archive, stage)
            tree = stage / "opt" / "kata"
            trusted_directory(tree)
            binary = tree / "bin" / SHIM
            if not binary.is_file() or not os.access(binary, os.X_OK):
                fail("官方归档中未找到可执行的 Kata shim。")
            if args.tasi_profile:
                configure_profile(tree, arm64=platform == "linux/arm64")
            (tree / ".tasi-install").write_text(checksum + "\n")
            if os.path.lexists(ROOT):
                fail("安装目录已变化，请重新检查。")
            tree.rename(ROOT)
    LINK.symlink_to(target)
    print("已安装 Kata", VERSION, "到", ROOT, "。未修改 Docker 默认运行时。")


# Optional profile for a *new*, dedicated Kata 4.4.0 Go/QEMU installation.
# Static sizing adds one vCPU and 256 MiB of VM overhead to the OCI workload.
# Limit the Linux guest at boot, never edit procfs values or weaken TASI checks.
QEMU_LAUNCHER = r'''#!/usr/bin/python3 -I
import os
import re
import sys

binary = @QEMU@
cpu_model = @CPU_MODEL@
args = sys.argv[1:]
if any(key in args for key in ("-cpu", "-smp", "-append")):
    # Keep the packaged QEMU binary and its descriptor arguments intact.
    if any(args.count(key) != 1 for key in ("-cpu", "-smp", "-m", "-append")):
        sys.exit("Unexpected Kata QEMU launch parameters")
    model = args.index("-cpu") + 1
    if args[model].split(",")[0] != "host":
        sys.exit("Unexpected QEMU CPU selection")
    args[model] = cpu_model + args[model][len("host"):].rstrip(",")
    smp = args.index("-smp") + 1
    memory = args.index("-m") + 1
    memory_options = args[memory].split(",")
    cpu = re.fullmatch(r"(?:cpus=)?([0-9]+)", args[smp].split(",")[0])
    ram = re.fullmatch(r"(?:size=)?([0-9]+)M?", memory_options[0])
    if not cpu or not ram:
        sys.exit("Unknown Kata resource format")
    cores, mib = int(cpu[1]) - 1, int(ram[1]) - 256
    if cores < 1 or mib < 512:
        sys.exit("Explicit CPU and memory quotas are required")
    if cpu_model == "host":
        # Kata can populate QEMU's topology limits from the host. Cap the
        # ARM guest topology at its boot size plus room for the Kata NVDIMM.
        boot_cores = cores + 1
        args[smp] = f"{boot_cores},cores=1,threads=1,sockets={boot_cores},maxcpus={boot_cores}"
        args[memory] = ",".join(f"maxmem={mib + 256 + 1024}M" if part.startswith("maxmem=") else part
                                for part in memory_options)
    cmdline = args.index("-append") + 1
    # The Go runtime normally supplies nr_cpus=DefaultMaxVCPUs itself.
    counts = re.findall(r"(?<!\S)nr_cpus=(\S+)", args[cmdline])
    if counts not in ([], [str(cores + 1)]) or re.search(r"(?<!\S)mem=", args[cmdline]):
        sys.exit("Conflicting guest resource limits")
    if counts:
        args[cmdline] = re.sub(r"(?<!\S)nr_cpus=\d+", "nr_cpus=%d" % cores, args[cmdline])
    else:
        args[cmdline] += " nr_cpus=%d" % cores
    args[cmdline] += " mem=%dM" % mib
os.execv(binary, [binary] + args)
'''


def configure_profile(tree, *, arm64):
    folder = tree / "share/defaults/kata-containers"
    source = folder / "configuration-qemu.toml"
    if not source.is_file() or source.is_symlink() or os.path.lexists(SYSTEM_CONFIG):
        fail("QEMU 模板缺失或已有系统配置，拒绝覆盖。")
    text = source.read_text()
    original = re.findall(r'^path\s*=\s*"(/opt/kata/bin/qemu[-a-zA-Z0-9._]+)"', text, re.M)
    expected_qemu = "qemu-system-aarch64" if arm64 else "qemu-system-x86_64"
    if (len(original) != 1 or Path(original[0]).name != expected_qemu
            or not os.access(tree / Path(original[0]).relative_to(VENDOR_ROOT), os.X_OK)):
        fail("无法核对官方 QEMU 可执行文件。")
    adapter = tree / "bin/tasi-qemu"
    with adapter.open("x") as out:
        out.write(QEMU_LAUNCHER.replace("@QEMU@", repr(original[0]))
                  .replace("@CPU_MODEL@", repr("host" if arm64 else "Nehalem-IBRS")))
    adapter.chmod(0o755)
    for key, val in {
        "path": '"/opt/kata/bin/tasi-qemu"',
        "valid_hypervisor_paths": '["/opt/kata/bin/tasi-qemu"]',
        "static_sandbox_resource_mgmt": "true",
        "default_vcpus": "1",
        "default_memory": "256",
    }.items():
        text, count = re.subn(r"^" + key + r"[ \t]*=.*$", key + " = " + val, text, flags=re.M)
        if count != 1:
            fail("官方模板不兼容，检查字段 " + key)
    profile = folder / "configuration-tasi.toml"
    with profile.open("x") as out:
        out.write(text)
    default = folder / "configuration.toml"
    if os.path.lexists(default):
        default.rename(folder / "configuration.vendor.toml")
    default.symlink_to(profile.name)
    (tree / ".tasi-qemu-profile").write_text(VERSION + "\n")


def controller_id():
    directory = Path(sys.argv[1]).resolve().parent
    deployment_file = directory / ".execution-deployment-id"
    filters = ["--filter", "name=^/" + CONTROLLER + "$"]
    if os.path.lexists(deployment_file):
        if deployment_file.is_symlink() or not deployment_file.is_file():
            fail("无效的 .execution-deployment-id。")
        deployment = deployment_file.read_text(encoding="ascii").strip()
        if not re.fullmatch("[a-f0-9]{16}", deployment):
            fail("无效的 .execution-deployment-id。")
        filters = ["--filter", "name=^/" + CONTROLLER + "(-" + deployment + ")?$",
                   "--filter", "label=io.tasi.execution=" + deployment]
    elif (directory / "package.env").is_file():
        return None
    ids = docker("container", "ls", "--quiet", "--no-trunc", *filters)
    if not ids:
        return None
    if not re.fullmatch("[a-f0-9]{64}", ids):
        fail("控制器标识异常。")
    return ids


def controller_status(cid, *, wait=False):
    # Only request the readiness bit and aggregate task count over the private socket.
    code = """
import json, socket, sys, time
deadline = time.monotonic() + int(sys.argv[1])
with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(8)
    while True:
        try:
            s.connect('/run/tasi-execution/kata-v1.sock')
            break
        except (FileNotFoundError, ConnectionRefusedError):
            if time.monotonic() >= deadline:
                sys.exit('TASI controller socket unavailable')
            time.sleep(1)
    s.sendall(b'{"type":"instances"}\\n')
    status = json.loads(s.makefile('rb').readline(8388608))['result']
    print(json.dumps([status['isolation_ready'], sum(len(row['sessions']) for row in status['instances'])]))
"""
    wait_seconds = 75 if wait else 0
    ready, active = json.loads(docker("exec", cid, "python", "-I", "-B", "-c", code,
                                      str(wait_seconds), timeout=wait_seconds + 15))
    if type(ready) is not bool or type(active) is not int or active < 0:
        fail("控制器版本不支持隔离验收。")
    return ready, active


def check_guest(image):
    # Mirror DockerBackend._preflight with the controller's pinned worker.
    probe = "tasi-kata-check-" + uuid.uuid4().hex
    timeout = 60
    command = ["run", "--name", probe, "--rm", "--pull=never", "--runtime=" + RUNTIME, "--cgroupns=private",
               "--hostname=tasi-sandbox", "--network=none", "--read-only", "--ipc=private",
               "--cap-drop=ALL", "--security-opt=no-new-privileges:true", "--user=65534:65534",
               "--pids-limit=128", "--no-healthcheck", "--log-driver=none", "--cpus=2", "--memory=4096m",
               "--env=TASI_VCPUS=2", "--env=TASI_MEMORY_MIB=4096", "--env=TASI_WORKSPACE_GIB=10",
               "--tmpfs=/tmp:rw,nosuid,nodev,size=16m,mode=1777",
               "--entrypoint", "python", image, "-I", "-B", "/opt/tasi/session_manager.py", "probe"]
    print("正在使用独立临时虚拟机验收 TASI 工作镜像（最多等待 %d 秒）…" % timeout, flush=True)
    try:
        response = json.loads(docker(*command, timeout=timeout))
    except subprocess.TimeoutExpired:
        try:
            docker("container", "rm", "-f", probe, timeout=5)
        except (OSError, subprocess.SubprocessError):
            print("请检查临时验收容器 %s。" % probe, file=sys.stderr)
        fail("Kata 虚拟机启动在 %d 秒内未完成。请检查 Docker、containerd 和 Kata 的主机日志。" % timeout)
    boot = uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip()).hex
    if (not isinstance(response, list) or len(response) != 2 or not int(boot, 16)
            or not all(isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v) for v in response)
            or response[0] == hashlib.sha256(boot.encode()).hexdigest()):
        fail("未通过独立内核校验。未重启控制器。")
    arm64_identity = hashlib.sha256(b"linux/arm64").hexdigest()
    if host_platform() == "linux/arm64":
        if response[1] != arm64_identity:
            fail("未通过 ARM64 Kata 客户机校验。未重启控制器。")
    else:
        models = set(re.findall(r"^model name\s*:\s*(.+)$", Path("/proc/cpuinfo").read_text(), re.M))
        if (len(models) != 1 or response[1] in
                (arm64_identity, hashlib.sha256(models.pop().strip().encode()).hexdigest())):
            fail("未通过虚拟 CPU 型号校验。未重启控制器。")
    print("TASI 预检通过，已验证独立内核、CPU 与内存额度及磁盘统计过滤。")


def verify(args):
    cid = controller_id()
    if not cid:
        if args.restart_controller:
            fail("没有运行中的 TASI 控制器，请先启动含 Docker 沙箱的 TASI 部署包。")
        runtime = ROOT / "bin/kata-runtime"
        if not os.access(runtime, os.X_OK):
            fail("未找到 kata-runtime，无法验收主机。")
        run([str(runtime), "check"])
        print("通过 Kata 主机检查。尚未验证 TASI，请启动控制器后运行 --check。")
        return
    labels = docker("container", "inspect", "-f",
                    '{{index .Config.Labels "io.tasi.isolation"}} {{index .Config.Labels "io.tasi.worker-image"}}', cid)
    match = re.fullmatch(r"kata-v1 (sha256:[0-9a-f]{64})", labels)
    if not match:
        fail("请先部署支持 kata-v1 的 TASI 控制器。")
    image = match[1]
    worker = json.loads(docker("image", "inspect", "-f", "{{json .}}", image))
    config = worker.get("Config") or {}
    labels = config.get("Labels") or {}
    if (worker.get("Id") != image or worker.get("Os") != "linux"
            or worker.get("Architecture") != host_platform().split("/")[1] or config.get("Volumes")
            or config.get("OnBuild") or labels.get("io.tasi.isolation") != "kata-v1"
            or labels.get("io.tasi.session-worker") != "1"):
        fail("工作镜像与控制器版本不匹配。")
    check_guest(image)
    ready, active = controller_status(cid)
    if ready:
        print("TASI 控制器已就绪，无需重启。")
        return
    if not args.restart_controller:
        if args.check:
            fail("控制器仍暂停。请在空闲时使用 --restart-controller 重新验收并启动。")
        print("控制器仍暂停。可在空闲时使用 --restart-controller 重新执行预检。")
        return
    if active or controller_id() != cid:
        fail("存在活动任务或控制器已变化，取消重启。")
    print("仅重启空闲且暂停的 TASI 控制器。", flush=True)
    docker("restart", "--time", "60", cid, timeout=100)
    if controller_status(cid, wait=True)[0]:
        print("控制器已通过隔离验收。")
        return
    fail("控制器未通过启动验收。请检查 docker logs --tail 30 %s。" % cid)


def main():
    parser = argparse.ArgumentParser(prog="install_kata.sh", allow_abbrev=False,
                                     description="在 TASI Docker 宿主机安装并检查 Kata " + VERSION,
                                     epilog="无参数时安装上游默认配置。TASI 专用主机首次安装请加 --tasi-profile。")
    parser.add_argument("--archive", type=Path, help="使用已下载的官方归档")
    parser.add_argument("--archive-dir", type=Path, help="打包时缓存固定版本的官方归档，存在时校验复用")
    parser.add_argument("--stage", type=Path, help="仅为安装包准备并校验官方归档，不安装到本机")
    parser.add_argument("--platform", choices=("linux/amd64", "linux/arm64"), help="仅用于备料，指定归档架构")
    parser.add_argument("--tasi-profile", action="store_true", help="仅全新专用主机，启用 TASI QEMU 客户机资源限制")
    parser.add_argument("--check", action="store_true", help="仅检查现有安装，不安装或重启服务")
    parser.add_argument("--restart-controller", action="store_true", help="验收通过后仅重启已暂停且空闲的 TASI 控制器")
    args = parser.parse_args(sys.argv[2:])
    if args.archive_dir and (not args.stage or args.archive):
        parser.error("--archive-dir 仅可用于 --stage，且不能与 --archive 同时指定")
    if args.platform and not args.stage:
        parser.error("--platform 仅可用于 --stage")
    if args.stage:
        if args.check or args.tasi_profile or args.restart_controller:
            parser.error("--stage 不能与安装或检查选项一起使用")
        media = release_media(args.platform or host_platform())
        with tempfile.TemporaryDirectory(dir=args.stage) as tmp:
            path = Path(tmp) / media[0]
            stage_archive(path, args.archive, args.archive_dir, media)
            path.rename(args.stage / media[0])
        return
    if args.check and (args.restart_controller or args.archive or args.tasi_profile):
        parser.error("--check 不能与安装、重启选项同时使用")
    os.umask(0o022)
    info = host_check()
    installed = kata_runtime_installed(info)
    if (ROOT / ".tasi-install").is_file() or (not args.check and not installed):
        check_pidfd()
    if not args.check:
        if not args.archive and (Path(sys.argv[1]).resolve().parent / "images/sandbox/manifest.json").is_file():
            args.archive = Path(sys.argv[1]).resolve().with_name(release_media(host_platform())[0])
        install(args, info)
    elif not installed:
        fail("未找到 Kata shim。请先安装 Kata。")
    verify(args)


if __name__ == "__main__":
    # Python 3.6 may use ASCII for the console in a minimal Linux image.
    for name in ("stdout", "stderr"):
        stream = getattr(sys, name)
        if stream.encoding != "utf-8":
            setattr(sys, name, open(stream.fileno(), "w", buffering=1, encoding="utf-8",
                                    errors="backslashreplace", closefd=False))
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print("安装或预检失败。请检查 KVM、Docker 的 shim 路径、Kata 资源及 CPU 配置。", file=sys.stderr)
        if isinstance(error, subprocess.CalledProcessError):
            print("命令 %s 退出码 %s" % (error.cmd[0], error.returncode), file=sys.stderr)
        else:
            print(error, file=sys.stderr)
        sys.exit(1)
PYTHON
