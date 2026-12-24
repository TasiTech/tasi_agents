"""Exercise the release installer with temporary paths and a simulated Docker Engine."""

import ast
import errno
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/release/install_kata.sh"
IMAGE = "sha256:" + "a" * 64
CID = "b" * 64
TEMPLATE = """[hypervisor.qemu]
path = "/opt/kata/bin/qemu-system-x86_64"
valid_hypervisor_paths = ["/opt/kata/bin/qemu-system-x86_64"]
default_vcpus = 1
default_memory = 2048
[runtime]
static_sandbox_resource_mgmt = false
"""


def test_offline_packaging_scripts_parse_on_python36():
    source = SCRIPT.read_text(encoding="utf-8").split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
    ast.parse(source, filename=str(SCRIPT), feature_version=(3, 6))
    for script in (SCRIPT.with_name("offline_sandbox.py"),
                   SCRIPT.parents[2] / "src/agent/sandbox/image_archive.py"):
        ast.parse(script.read_text(encoding="utf-8"), filename=str(script), feature_version=(3, 6))


@pytest.fixture
def kata(tmp_path):
    source = SCRIPT.read_text(encoding="utf-8").split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
    mod = ModuleType("installer")
    exec(compile(source, str(SCRIPT), "exec"), vars(mod))
    mod.ROOT = tmp_path / "opt/kata"
    mod.LINK = tmp_path / "bin" / mod.SHIM
    mod.SYSTEM_CONFIG = tmp_path / "etc/configuration.toml"
    mod.host_platform = Mock(return_value="linux/amd64")
    mod.trusted_directory = Mock()
    mod.real_run = mod.run
    mod.run = Mock(side_effect=AssertionError("Unexpected subprocess in installer tests"))
    mod.shutil = SimpleNamespace(which=lambda name, path: None if name == mod.SHIM else name,
                                 copyfile=mod.shutil.copyfile)
    return mod


@pytest.fixture
def archive(kata, tmp_path):
    bundle = tmp_path / kata.ARCHIVE
    bundle.write_bytes(b"mock release")
    kata.SHA256 = hashlib.sha256(bundle.read_bytes()).hexdigest()

    def extract(cmd, timeout):
        assert cmd[0] == "tar" and cmd[-2] == "-C"
        tree = Path(cmd[-1]) / "opt/kata"
        (tree / "bin").mkdir(parents=True)
        arm64 = kata.host_platform() == "linux/arm64"
        qemu = "qemu-system-aarch64" if arm64 else "qemu-system-x86_64"
        for name in (kata.SHIM, qemu):
            binary = tree / "bin" / name
            binary.write_bytes(b"vendor")
            binary.chmod(0o755)
        configs = tree / "share/defaults/kata-containers"
        configs.mkdir(parents=True)
        (configs / "configuration-qemu.toml").write_text(TEMPLATE.replace("qemu-system-x86_64", qemu))
        (configs / "configuration.toml").symlink_to("configuration-qemu.toml")

    kata.run = Mock(side_effect=extract)
    return SimpleNamespace(archive=bundle, tasi_profile=True)


def test_stage_local_archive_verifies_without_installation(kata, archive, tmp_path, monkeypatch):
    directory = tmp_path / "media"
    directory.mkdir()
    monkeypatch.setattr(sys, "argv", ["-", str(SCRIPT), "--stage", str(directory), "--archive", str(archive.archive)])
    kata.host_check = Mock(side_effect=AssertionError("staging must not require host privileges"))
    kata.main()
    assert (directory / kata.ARCHIVE).read_bytes() == b"mock release"
    archive.archive.write_bytes(b"modified")
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.main()
    assert (directory / kata.ARCHIVE).read_bytes() == b"mock release"


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Kata archive cache uses Linux file locks")
def test_builds_share_one_verified_download(kata, archive, tmp_path):
    content = archive.archive.read_bytes()
    cache = tmp_path / "cache"

    def fetch(command, timeout):
        Path(command[command.index("--output") + 1]).write_bytes(content)

    kata.run = Mock(side_effect=fetch)
    destinations = [tmp_path / "package-a.tar.zst", tmp_path / "package-b.tar.zst"]
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda output: kata.stage_archive(output, None, cache), destinations))

    kata.run.assert_called_once()
    assert (cache / kata.ARCHIVE).read_bytes() == content
    assert all(output.read_bytes() == content for output in destinations)
    (cache / kata.ARCHIVE).write_bytes(b"corrupt cache")
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.stage_archive(tmp_path / "invalid.tar.zst", None, cache)
    kata.run.assert_called_once()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Kata archive cache uses Linux file locks")
def test_invalid_download_is_never_published_to_cache(kata, archive, tmp_path):
    cache = tmp_path / "cache"

    def fetch(command, timeout):
        Path(command[command.index("--output") + 1]).write_bytes(b"invalid")

    kata.run = Mock(side_effect=fetch)
    destination = tmp_path / "package.tar.zst"
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.stage_archive(destination, None, cache)
    assert not (cache / kata.ARCHIVE).exists()
    assert not (cache / ("." + kata.ARCHIVE + ".part")).exists()
    assert not destination.exists()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Kata archive cache uses Linux file locks")
def test_cache_resumes_an_interrupted_download(kata, archive, tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    partial = cache / ("." + kata.ARCHIVE + ".part")
    partial.write_bytes(b"mock ")

    def fetch(command, timeout):
        assert command[command.index("--continue-at") + 1] == "-"
        assert Path(command[command.index("--output") + 1]) == partial
        with partial.open("ab") as output:
            output.write(b"release")

    kata.run = Mock(side_effect=fetch)
    result = tmp_path / "package.tar.zst"
    kata.stage_archive(result, None, cache)
    assert result.read_bytes() == archive.archive.read_bytes()
    assert not partial.exists()


def test_arm64_stage_uses_separate_archive_pin(kata, archive, tmp_path, monkeypatch):
    directory = tmp_path / "arm-stage"
    directory.mkdir()
    name, _, url = kata.release_media("linux/arm64")
    assert name == "kata-go-static-4.4.0-arm64.tar.zst"
    assert url.endswith("/4.4.0/" + name)
    monkeypatch.setattr(sys, "argv", ["-", str(SCRIPT), "--stage", str(directory), "--platform", "linux/arm64",
                                     "--archive", str(archive.archive)])
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.main()
    kata.ARM64_SHA256 = kata.SHA256
    kata.main()
    assert (directory / name).read_bytes() == archive.archive.read_bytes()
    assert not (directory / kata.ARCHIVE).exists()


def test_offline_install_and_repair_link_without_overwrite(kata, archive, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["-", str(archive.archive.with_name("install_kata.sh"))])
    archive.archive = None  # Auto-discover the archive next to the installer.
    kata.install(archive, {})
    assert kata.LINK.resolve() == kata.ROOT / "bin" / kata.SHIM
    configs = kata.ROOT / "share/defaults/kata-containers"
    assert (configs / "configuration.vendor.toml").read_text() == TEMPLATE
    text = (configs / "configuration.toml").read_text()
    assert 'path = "/opt/kata/bin/tasi-qemu"' in text
    assert "static_sandbox_resource_mgmt = true" in text
    assert "default_memory = 256" in text
    assert (kata.ROOT / "bin/qemu-system-x86_64").read_bytes() == b"vendor"
    compile((kata.ROOT / "bin/tasi-qemu").read_text(), "launcher", "exec")
    kata.LINK.unlink()
    kata.install(archive, {})
    assert kata.LINK.is_file()
    kata.run.assert_called_once()


def test_arm64_install_selects_verified_arm_archive_and_preserves_kvm_cpu(kata, archive):
    kata.host_platform.return_value = "linux/arm64"
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.install(archive, {})
    kata.ARM64_SHA256 = kata.SHA256
    kata.install(archive, {})
    assert (kata.ROOT / ".tasi-install").read_text().strip() == kata.ARM64_SHA256
    adapter = (kata.ROOT / "bin/tasi-qemu").read_text()
    argv = ["tasi-qemu", "-cpu", "host,pmu=off", "-smp", "3,cores=1,threads=1,sockets=64,maxcpus=64",
            "-m", "4352M,slots=10,maxmem=131072M", "-append", "quiet nr_cpus=3"]
    with patch.object(sys, "argv", argv), patch("os.execv") as launch:
        exec(compile(adapter, "ARM64 launcher", "exec"), {})
    qemu, args = launch.call_args.args
    assert qemu == "/opt/kata/bin/qemu-system-aarch64"
    assert args[2] == "host,pmu=off" and args[-1] == "quiet nr_cpus=2 mem=4096M"
    assert args[4] == "3,cores=1,threads=1,sockets=3,maxcpus=3"
    assert args[6] == "4352M,slots=10,maxmem=5376M"


def test_checksum_failure_never_extracts(kata, archive):
    archive.archive.write_bytes(b"bad")
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.install(archive, {})
    kata.run.assert_not_called()
    assert not kata.ROOT.exists() and not kata.LINK.is_symlink()
    assert not list(kata.ROOT.parent.iterdir())


@pytest.mark.skipif(sys.platform != "linux" or not shutil.which("tar") or not shutil.which("zstd"),
                    reason="Requires Linux, tar and zstd")
@pytest.mark.parametrize("with_cli", [True, False])
def test_extract_real_zstd_fixture(kata, archive, tmp_path, with_cli):
    fixture = tmp_path / "release"
    kata.run(["tar", "-C", str(fixture)], timeout=10)
    subprocess.run(["tar", "--use-compress-program=zstd", "-cf", str(archive.archive),
                    "-C", str(fixture), "opt"], check=True, timeout=10)
    kata.SHA256 = hashlib.sha256(archive.archive.read_bytes()).hexdigest()
    kata.run = kata.real_run
    if not with_cli:
        kata.shutil.which = lambda name, path: name if name == "tar" else None
    kata.install(archive, {})
    assert kata.LINK.read_bytes() == b"vendor"
    assert (kata.ROOT / ".tasi-qemu-profile").read_text().strip() == kata.VERSION


def test_online_download_is_pinned(kata, tmp_path):
    path = tmp_path / kata.ARCHIVE
    path.write_bytes(b"untrusted")
    kata.run = Mock()
    with pytest.raises(SystemExit, match="SHA-256"):
        kata.download(path, None)
    cmd = kata.run.call_args.args[0]
    assert cmd[:6] == ["curl", "-q", "--proto", "=https", "--proto-redir", "=https"]
    assert "--progress-bar" in cmd and "--silent" not in cmd
    assert cmd[-1] == "https://github.com/kata-containers/kata-containers/releases/download/4.4.0/kata-go-static-4.4.0-amd64.tar.zst"


def test_existing_runtime_keeps_config(kata, archive):
    kata.ROOT.mkdir(parents=True)
    sentinel = kata.ROOT / "existing"
    sentinel.write_text("unmanaged")
    with pytest.raises(SystemExit, match="/opt/kata"):
        kata.install(archive, {})
    with pytest.raises(SystemExit, match="--check"):
        kata.install(archive, {"Runtimes": {kata.RUNTIME: {}}})
    assert sentinel.read_text() == "unmanaged"
    kata.run.assert_not_called()


def test_existing_system_config_refuses_customization(kata, archive):
    kata.SYSTEM_CONFIG.parent.mkdir()
    kata.SYSTEM_CONFIG.write_text("local")
    with pytest.raises(SystemExit, match="已有系统配置"):
        kata.install(archive, {})
    assert not kata.ROOT.exists()
    assert kata.SYSTEM_CONFIG.read_text() == "local"


def test_no_profile_preserves_vendor_default(kata, archive):
    archive.tasi_profile = False
    kata.install(archive, {})
    assert (kata.ROOT / "share/defaults/kata-containers/configuration.toml").read_text() == TEMPLATE
    assert not (kata.ROOT / "bin/tasi-qemu").exists()


def test_check_never_installs(kata, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["-", str(SCRIPT), "--check"])
    kata.host_check = Mock(return_value={"Runtimes": {kata.RUNTIME: {}}})
    kata.install = Mock()
    kata.verify = Mock()
    with patch("os.umask"):
        kata.main()
    kata.install.assert_not_called()
    kata.verify.assert_called_once()
    sys.argv.append("--restart-controller")
    with pytest.raises(SystemExit) as exc:
        kata.main()
    assert exc.value.code == 2


@pytest.mark.parametrize("fd", [-1, 3])
def test_pidfd_preflight_checks_the_system_call_and_closes_the_fd(kata, fd):
    with patch("ctypes.CDLL") as library, patch("ctypes.get_errno", return_value=errno.ENOSYS), \
            patch.object(kata.os, "close") as close:
        syscall = library.return_value.syscall
        syscall.return_value = fd
        if fd < 0:
            with pytest.raises(SystemExit, match="pidfd_open 不可用"):
                kata.check_pidfd()
            close.assert_not_called()
        else:
            kata.check_pidfd()
            close.assert_called_once_with(fd)
        syscall.assert_called_once_with(434, kata.os.getpid(), 0)


@pytest.mark.parametrize("managed, check_only, expected", [(False, False, True), (True, True, True), (False, True, False)])
def test_only_bundled_kata_requires_pidfd_preflight(kata, monkeypatch, managed, check_only, expected):
    if managed:
        kata.ROOT.mkdir(parents=True)
        (kata.ROOT / ".tasi-install").write_text(kata.SHA256)
    kata.host_check = Mock(return_value={"Runtimes": {kata.RUNTIME: {}}} if check_only else {})
    kata.check_pidfd = Mock(side_effect=SystemExit("pidfd_open unavailable"))
    kata.install = Mock()
    kata.verify = Mock()
    monkeypatch.setattr(sys, "argv", ["-", str(SCRIPT)] + (["--check"] if check_only else []))
    with patch("os.umask"):
        if expected:
            with pytest.raises(SystemExit, match="pidfd_open unavailable"):
                kata.main()
        else:
            kata.main()
    assert kata.check_pidfd.called == expected
    assert kata.verify.called != expected
    kata.install.assert_not_called()


def test_packaged_kata_check_selects_only_its_deployment(kata, tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["-", str(tmp_path / "install_kata.sh")])
    (tmp_path / "package.env").touch()
    kata.docker = Mock(return_value=CID)
    assert kata.controller_id() is None
    kata.docker.assert_not_called()

    deployment = "1234567890abcdef"
    (tmp_path / ".execution-deployment-id").write_text(deployment + "\n")
    assert kata.controller_id() == CID
    kata.docker.assert_called_once_with(
        "container", "ls", "--quiet", "--no-trunc", "--filter",
        f"name=^/tasi-execution-controller(-{deployment})?$", "--filter", f"label=io.tasi.execution={deployment}",
    )


def test_probe_rejects_host_and_bad_responses(kata):
    host = {"boot_id": "0b17dcab-5a4b-46cb-aacf-5567d401a610", "cpuinfo": "model name : host\n"}
    kata.Path = lambda path: SimpleNamespace(read_text=lambda: host[path.split("/")[-1]])
    kata.docker = Mock()
    for response in ([], ["a" * 64, hashlib.sha256(b"host").hexdigest()],
                     [hashlib.sha256(host["boot_id"].replace("-", "").encode()).hexdigest(), "b" * 64]):
        kata.docker.return_value = json.dumps(response)
        with pytest.raises(SystemExit, match="独立内核|虚拟 CPU"):
            kata.check_guest(IMAGE)
    kata.docker.return_value = json.dumps(["a" * 64, "b" * 64])
    kata.check_guest(IMAGE)
    cmd = kata.docker.call_args.args
    assert "--runtime=io.containerd.kata.v2" in cmd and "--network=none" in cmd
    assert "--read-only" in cmd and "--pull=never" in cmd and cmd[-1] == "probe"


def test_arm64_probe_requires_a_separate_kernel_and_matching_architecture(kata):
    kata.host_platform.return_value = "linux/arm64"
    boot_id = "0b17dcab-5a4b-46cb-aacf-5567d401a610"

    def read_boot(path):
        assert path == "/proc/sys/kernel/random/boot_id"
        return SimpleNamespace(read_text=lambda: boot_id)

    kata.Path = read_boot
    arm64_identity = hashlib.sha256(b"linux/arm64").hexdigest()
    host_identity = hashlib.sha256(boot_id.replace("-", "").encode()).hexdigest()
    kata.docker = Mock(return_value=json.dumps(["a" * 64, arm64_identity]))
    kata.check_guest(IMAGE)
    for result in ([host_identity, arm64_identity], ["a" * 64, "b" * 64]):
        kata.docker.return_value = json.dumps(result)
        with pytest.raises(SystemExit, match="独立内核|ARM64 Kata"):
            kata.check_guest(IMAGE)


def test_guest_timeout_reports_deadline_and_cleans_up_probe(kata):
    kata.docker = Mock(side_effect=[subprocess.TimeoutExpired("docker run", 60), ""])
    with pytest.raises(SystemExit, match="60 秒内未完成"):
        kata.check_guest(IMAGE)
    start, cleanup = kata.docker.call_args_list
    name = start.args[start.args.index("--name") + 1]
    assert cleanup.args == ("container", "rm", "-f", name)
    assert cleanup.kwargs["timeout"] == 5


@pytest.mark.parametrize("ready,active,restart,expect", [
    (True, 0, True, "skip"), (False, 1, True, "block"), (False, 0, True, "restart"),
    (False, 0, False, "block"),
])
def test_controller_restart_gate(kata, ready, active, restart, expect):
    args = SimpleNamespace(restart_controller=restart, check=not restart)
    kata.controller_id = Mock(return_value=CID)
    kata.check_guest = Mock()
    kata.controller_status = Mock(side_effect=[(ready, active), (True, 0)])
    worker = {"Id": IMAGE, "Os": "linux", "Architecture": "amd64", "Config": {"Labels": {
        "io.tasi.session-worker": "1", "io.tasi.isolation": "kata-v1"}}}
    kata.docker = Mock(side_effect=["kata-v1 " + IMAGE, json.dumps(worker), CID])
    if expect == "block":
        with pytest.raises(SystemExit):
            kata.verify(args)
    else:
        kata.verify(args)
    kata.check_guest.assert_called_once_with(IMAGE)
    assert kata.docker.call_count == (3 if expect == "restart" else 2)
    if expect == "restart":
        kata.docker.assert_called_with("restart", "--time", "60", CID, timeout=100)
        kata.controller_status.assert_called_with(CID, wait=True)


def test_controller_protocol(kata):
    kata.docker = Mock(return_value="[false, 1]")
    assert kata.controller_status(CID, wait=True) == (False, 1)
    code, timeout = kata.docker.call_args.args[-2:]
    assert timeout == "75"
    with patch("socket.socket") as socket, patch.object(sys, "argv", ["-c", timeout]), patch("time.sleep"):
        sock = socket.return_value.__enter__.return_value
        sock.connect.side_effect = [ConnectionRefusedError(), None]
        sock.makefile.return_value.readline.return_value = json.dumps({
            "result": {"isolation_ready": False, "instances": [{"sessions": [{}]}]}})
        exec(compile(code, "status", "exec"), {})
        sock.sendall.assert_called_once_with(b'{"type":"instances"}\n')


def test_worker_with_implicit_volumes_never_starts(kata):
    kata.controller_id = Mock(return_value=CID)
    kata.check_guest = Mock()
    worker = {"Id": IMAGE, "Os": "linux", "Config": {"Volumes": {"/data": {}}, "Labels": {
        "io.tasi.session-worker": "1", "io.tasi.isolation": "kata-v1"}}}
    kata.docker = Mock(side_effect=["kata-v1 " + IMAGE, json.dumps(worker)])
    with pytest.raises(SystemExit, match="镜像"):
        kata.verify(SimpleNamespace(restart_controller=True))
    kata.check_guest.assert_not_called()


@pytest.mark.parametrize("smp,ram,cmdline,expected", [
    ("3,cores=1,threads=1,sockets=3,maxcpus=3", "4352M,slots=10,maxmem=10000M",
     "quiet nr_cpus=3 ro", "quiet nr_cpus=2 ro mem=4096M"),
    ("cpus=2", "size=768M", "quiet", "quiet nr_cpus=1 mem=512M"),
    ("3", "4352M", "nr_cpus=3 mem=32G", None),
    ("3", "4352M", "nr_cpus=8", None),
    ("3", "4G", "quiet", None),
    ("1", "256M", "quiet", None),
])
def test_qemu_launcher(kata, smp, ram, cmdline, expected):
    source = (kata.QEMU_LAUNCHER.replace("@QEMU@", repr("/opt/kata/bin/qemu-system-x86_64"))
              .replace("@CPU_MODEL@", repr("Nehalem-IBRS")))
    argv = ["tasi-qemu", "-cpu", "host,pmu=off", "-smp", smp, "-m", ram, "-append", cmdline]
    with patch.object(sys, "argv", argv), patch("os.execv") as launch:
        if expected is None:
            with pytest.raises(SystemExit):
                exec(source, {})
            launch.assert_not_called()
        else:
            exec(source, {})
            assert launch.call_args.args[1][2] == "Nehalem-IBRS,pmu=off"
            assert launch.call_args.args[1][-1] == expected
