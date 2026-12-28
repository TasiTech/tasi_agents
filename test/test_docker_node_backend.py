"""Controller lifecycle against an inert Docker CLI. No daemon or worker required."""
from dataclasses import replace
import json
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace
import uuid

import pytest

from src.agent.vm import docker_backend as docker, guest_limits
from src.agent.vm.hypervisor import Machine
from src.agent.vm.node import NodeError, VMNode
from src.agent.vm.resources import DEFAULT_RESOURCES


DEPLOYMENT = "0123456789abcdef"
IMAGE = "sha256:" + "a" * 64
MACHINE = Machine(str(uuid.uuid4()), 1, 3, "b" * 64, **DEFAULT_RESOURCES)


def _labels(args):
    return dict(args[i + 1].split("=", 1) for i, a in enumerate(args) if a == "--label")


class Engine:
    def __init__(self):
        self.info = {"OSType": "linux", "CgroupVersion": "1", "CgroupDriver": "cgroupfs",
                     "MemoryLimit": True, "CpuCfsQuota": True, "PidsLimit": True, "SwapLimit": True}
        self.image = {"Os": "linux", "Id": IMAGE, "Config": {"Labels": {
            "io.tasi.session-worker": "1", "io.tasi.isolation": "kata-v1", "io.tasi.ssh-proxy": "1"}}}
        self.probe = json.dumps(["1" * 64, "2" * 64])
        self.boot = None
        self.runtime = docker.KATA_RUNTIME
        self.installed = {}
        self.containers = {}
        self.volumes = {}
        self.commands = []

    def _create(self, args):
        opts = dict(arg.split("=", 1) for arg in args if arg.startswith("--") and "=" in arg)
        cid = uuid.uuid4().hex * 2
        mount = args[args.index("--mount") + 1]
        name = re.fullmatch("type=volume,src=([^,]+),dst=/sessions,volume-nocopy", mount)[1]
        assert name in self.volumes
        entry, image, *cmd = args[args.index("--entrypoint") + 1:]
        assert image in self.installed or image == self.image["Id"]
        assert entry == "python" and cmd == ["-I", "-B", "/opt/tasi/session_manager.py"]
        labels = self.installed.get(image, self.image)["Config"]["Labels"]
        assert {"--pull=never", "--user=0:0", "--read-only", "--init=false", "--log-driver=none",
                "--restart=no", "--no-healthcheck", "--security-opt=no-new-privileges:true"}.issubset(args)
        self.containers[cid] = {
            "Name": "/" + args[args.index("--name") + 1], "Id": cid, "Image": image,
            "Config": {"User": opts["--user"], "Image": image, "Entrypoint": [entry], "Cmd": cmd,
                       "Env": [arg[6:] for arg in args if arg.startswith("--env=")], "Hostname": opts["--hostname"],
                       "WorkingDir": opts["--workdir"], "Labels": {**labels, **_labels(args)}},
            "HostConfig": {
                "Devices": [dict(zip(("PathOnHost","PathInContainer","CgroupPermissions"), arg[9:].split(":")))
                            for arg in args if arg.startswith("--device=")],
                "Runtime": opts["--runtime"], "CgroupnsMode": opts["--cgroupns"],
                "Privileged": False, "ReadonlyRootfs": True, "IpcMode": opts["--ipc"],
                "NetworkMode": opts["--network"], "SecurityOpt": [
                    "seccomp=" + Path(arg.removeprefix("--security-opt=seccomp=")).read_text()
                    if arg.startswith("--security-opt=seccomp=") else arg.removeprefix("--security-opt=")
                    for arg in args if arg.startswith("--security-opt=")
                ],
                "CapDrop": [opts["--cap-drop"]], "CapAdd": [s[10:] for s in args if s.startswith("--cap-add=")],
                "Tmpfs": dict(s[8:].split(":", 1) for s in args if s.startswith("--tmpfs=")),
                "PidsLimit": int(opts["--pids-limit"]), "NanoCpus": int(opts["--cpus"]) * 10**9,
                "Memory": int(opts["--memory"][:-1]) * 1024**2,
                "MemorySwap": int(opts.get("--memory-swap", "0m")[:-1]) * 1024**2,
                "RestartPolicy": {"Name": opts["--restart"]},
            },
            "Mounts": [{"Type": "volume", "Destination": "/sessions", "Name": name, "Driver": "local", "RW": True}],
            "State": {"Running": False, "Status": "created"},
        }
        return cid

    def __call__(self, *args, timeout=30):
        self.commands.append(args)
        if args[0] == "info":
            return json.dumps(self.info)
        if args[0] == "run":
            assert f"--runtime={self.runtime}" in args and "--mount" not in args
            assert args[-1] in ("probe", "native-probe", "runc-root-probe")
            if args[-1] == "runc-root-probe" and getattr(self, "root_probe_error", False):
                raise RuntimeError("Session namespaces unavailable")
            if self.probe is None:
                raise RuntimeError("Kata unavailable")
            return self.probe
        if args[0] == "exec":
            if "-c" in args:
                assert args[-2] == docker._CUDA_PROBE
                if getattr(self, "gpu_error", False):
                    raise RuntimeError("CUDA unavailable")
                return ""
            assert args[1:3] == ("--user", "65534:65534") and args[-1] == "probe"
            if self.runtime == "runc":
                return json.dumps(["a" * 64, args[3]])
            return json.dumps([self.boot or args[3], "2" * 64])
        if args[1] == "inspect":
            if args[0] == "image":
                return json.dumps(self.installed.get(args[-1], self.image))
            row = (self.volumes if args[0] == "volume" else self.containers)[args[-1]]
            return row["Name"] if args[-2] == "{{.Name}}" else json.dumps(row)
        if args[:2] == ("volume", "ls"):
            return "\n".join(self.volumes)
        if args[:2] == ("volume", "create"):
            assert args[-1] not in self.volumes
            self.volumes[args[-1]] = {"Name": args[-1], "Driver": "local", "Scope": "local", "Labels": _labels(args)}
            return args[-1]
        if args[:2] == ("container", "ls"):
            rows = list(self.containers.values())
            for i, flag in enumerate(args):
                if flag != "--filter":
                    continue
                key, value = args[i + 1].split("=", 1)
                if key == "name":
                    rows = [r for r in rows if re.search(value, r["Name"])]
                elif key == "volume":
                    rows = [r for r in rows if r["Mounts"][0]["Name"] == value]
                else:
                    assert key == "label"
                    field, content = value.split("=", 1)
                    rows = [r for r in rows if r["Config"]["Labels"].get(field) == content]
            return "\n".join(r["Id"] for r in rows)
        if args[:2] == ("container", "create"):
            return self._create(args)
        assert args[0] == "container" and args[-1] in self.containers
        if args[1] == "rm":
            assert len(args) == 3 and not self.containers[args[-1]]["State"]["Running"]
            del self.containers[args[-1]]
        else:
            assert args[1] in ("stop", "start")
            active = args[1] == "start"
            self.containers[args[-1]]["State"] = {"Running": active, "StartedAt": "now",
                                                  "Status": "running" if active else "exited"}
        return args[-1]


@pytest.fixture
def engine(monkeypatch):
    engine = Engine()
    monkeypatch.setattr(docker, "_docker", engine)
    monkeypatch.setattr(docker, "kernel_identity", lambda: ["a" * 64, "b" * 64])
    monkeypatch.setattr(docker, "arm64_kvm", lambda: False)
    return engine


def _backend():
    return docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT)


def test_explicit_runc_checks_pid_namespace_and_run_policy(engine, monkeypatch):
    engine.runtime = "runc"
    engine.probe = json.dumps(["a" * 64, "d" * 64])
    monkeypatch.setattr(docker, "container_identity", lambda: ["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode="docker")
    assert backend.isolation_ready and not backend.native_ready
    assert sum(command[0] == "run" for command in engine.commands) == 1
    assert not backend.docker_capabilities["root"] and not backend.gpu_groups
    backend.start(MACHINE)
    cid = backend.container_id(MACHINE)
    assert "TASI_CONTAINER_RUNTIME=runc" in engine.containers[cid]["Config"]["Env"]
    engine.containers[cid]["HostConfig"]["PidMode"] = "host"
    with pytest.raises(RuntimeError, match="Unexpected Docker worker configuration"):
        backend.container_id(MACHINE)
    engine.probe = json.dumps(["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode="docker")
    assert not backend.isolation_ready


def test_explicit_runc_root_recycles_container_and_keeps_volume(engine, monkeypatch, tmp_path):
    engine.runtime = "runc"
    engine.probe = json.dumps(["a" * 64, "d" * 64])
    engine.image["Config"]["Labels"]["io.tasi.runc-root"] = "1"
    monkeypatch.setattr(docker, "container_identity", lambda: ["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode="docker")
    assert backend.docker_capabilities["root"]
    assert backend.docker_capabilities["defaults"]["user"] == "agent"
    node = VMNode(tmp_path, backend)
    policy = {"user": "root", "network": False, "gpu_count": 0}
    try:
        lease = node.acquire("alice", "session", "run-1", docker=policy)
        first = node.machine_for_lease(lease)
        cid = backend.container_id(first)
        config = engine.containers[cid]["Config"]
        assert {"TASI_RUNC_ROOT=1", "TASI_ROOT_LAYER="} <= set(config["Env"])
        volume = backend.volume_name(first)
        assert node.release(lease)
        assert cid not in engine.containers and volume in engine.volumes
        lease = node.acquire("alice", "session", "run-2", docker=policy)
        second = node.machine_for_lease(lease)
        assert second.generation == first.generation + 1
        assert backend.volume_name(second) == volume
    finally:
        node.close()


@pytest.mark.parametrize("supported", [True, False])
def test_runc_root_profiles_are_verified_and_two_leases_share_one_container(engine, monkeypatch, tmp_path, supported):
    engine.runtime = "runc"
    engine.probe = json.dumps(["a" * 64, "d" * 64])
    engine.root_probe_error = not supported
    engine.image["Config"]["Labels"]["io.tasi.runc-root"] = "2"
    monkeypatch.setattr(docker, "container_identity", lambda: ["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode="docker")
    policy = {"user": "root", "network": False, "gpu_count": 0}
    assert backend.docker_capabilities["root"] is supported
    if not supported:
        with pytest.raises(ValueError):
            backend._environment(replace(MACHINE, docker=policy))
        return
    node = VMNode(tmp_path, backend)
    try:
        first = node.acquire("alice", "session-a", "run-a", docker=policy)
        second = node.acquire("alice", "session-b", "run-b", docker=policy)
        machine = node.machine_for_lease(first)
        cid = backend.container_id(machine)
        config = engine.containers[cid]
        assert backend.container_id(node.machine_for_lease(second)) == cid
        assert {"TASI_RUNC_ROOT=2", "TASI_ROOT_LAYER=" + "a" * 64} <= set(config["Config"]["Env"])
        assert node.release(first)
        assert backend.container_id(node.machine_for_lease(second)) == cid
        assert "SYS_ADMIN" not in config["HostConfig"]["CapAdd"]
        config["HostConfig"]["SecurityOpt"] = ["no-new-privileges:true"]
        with pytest.raises(RuntimeError, match="Unexpected Docker worker configuration"):
            backend.container_id(machine)
    finally:
        node.close()


def test_old_gateway_image_does_not_advertise_ssh(engine, monkeypatch):
    monkeypatch.setenv("TASI_HOST_IPV4", "10.2.3.4")
    del engine.image["Config"]["Labels"]["io.tasi.ssh-proxy"]
    backend = _backend()
    assert backend.docker_capabilities["network"] and not backend.docker_capabilities["ssh"]
    with pytest.raises(ValueError, match="SSH proxy unavailable"):
        backend._policy(replace(MACHINE, docker=dict(user="agent", gpu_count=0, network=True, ssh=True)))


@pytest.mark.parametrize("ssh", [False, True])
def test_private_network_only_reaches_gateway_with_host_and_bridge_exclusions(engine, monkeypatch, ssh):
    monkeypatch.setenv("TASI_ONLINE_EXCLUDE", "10.8.0.0/16")
    monkeypatch.delenv("TASI_HOST_IPV4", raising=False)
    caps = _backend().docker_capabilities
    assert not any(caps[key] for key in ("network", "private_network", "ssh"))
    monkeypatch.setenv("TASI_HOST_IPV4", "10.2.3.4")
    backend = _backend()
    calls = []
    monkeypatch.setattr(docker, "_public_link", lambda *args: calls.append(args) or ())
    monkeypatch.setattr(docker, "_bridge_subnets", lambda: ("172.17.0.0/16",))
    monkeypatch.setattr(backend, "_egress_bridge", lambda: "e" * 64)
    policy = dict(user="agent", gpu_count=0, network=True, private_network=True, private_networks=["10.0.0.0/8"])
    assert backend.docker_capabilities["ssh"] and not backend.docker_capabilities["defaults"].get("ssh")
    if ssh:
        policy["ssh"] = True
    machine = replace(MACHINE, docker=policy)
    backend.start(machine)
    cid = backend.container_id(machine)
    assert calls == [(cid, backend.image, "e" * 64,
                      ("10.8.0.0/16", "10.2.3.4/32", "172.17.0.0/16"), ["10.0.0.0/8"], ssh)]
    assert ("TASI_SESSION_SSH=1" in backend._environment(machine)) == ssh
    assert "TASI_SESSION_PRIVATE=1" in backend._environment(machine)
    assert "10.0.0.0/8" not in str(backend._environment(machine))
    engine.containers[cid]["Config"]["Env"].append("TASI_SESSION_SSH=1")
    with pytest.raises(RuntimeError, match="Unexpected Docker worker configuration"):
        backend.running(machine)


@pytest.mark.parametrize("mode", ["kata", "docker"])
def test_fresh_install_can_enable_network_without_custom_exclusions(engine, monkeypatch, mode):
    monkeypatch.delenv("TASI_ONLINE_EXCLUDE", raising=False)
    monkeypatch.setenv("TASI_HOST_IPV4", "10.2.3.4,198.51.100.20")
    if mode == "docker":
        engine.runtime = docker.DOCKER_RUNTIME
        engine.probe = json.dumps(["a" * 64, "d" * 64])
        monkeypatch.setattr(docker, "container_identity", lambda: ["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode=mode)
    assert backend.isolation_ready
    caps = backend.docker_capabilities
    assert all(caps[key] for key in ("network", "private_network", "ssh"))
    assert backend._policy(MACHINE) == {"user": "agent", "network": False, "gpu_count": 0}
    calls = []
    monkeypatch.setattr(docker, "_public_link", lambda *args: calls.append(args) or ())
    monkeypatch.setattr(docker, "_bridge_subnets", lambda: ("172.17.0.0/16",))
    monkeypatch.setattr(backend, "_egress_bridge", lambda: "e" * 64)
    policy = dict(user="agent", gpu_count=0, network=True, ssh=True)
    assert backend._policy(replace(MACHINE, docker={**policy, "private_network": True,
                                                  "private_networks": ["10.5.0.0/16"]}))["private_network"]
    machine = replace(MACHINE, docker=policy)
    backend.start(machine)
    cid = backend.container_id(machine)
    assert calls == [(cid, backend.image, "e" * 64,
                      ("10.2.3.4/32", "198.51.100.20/32", "172.17.0.0/16"), (), True)]


def test_sandbox_gateway_creates_and_reuses_only_its_deployment_bridge(engine, monkeypatch):
    backend = _backend()
    identity = "e" * 64
    name = f"tasi-execution-egress-{DEPLOYMENT}"
    owned = {"Id": identity, "Name": name, "Driver": "bridge", "Scope": "local", "Internal": False,
             "EnableIPv6": False, "Labels": {"io.tasi.execution": DEPLOYMENT}}
    created = []

    def network(kind, command, *args):
        assert kind == "network"
        if command == "ls":
            assert args == ("--no-trunc", "--quiet", "--filter", f"name=^{name}$")
            return identity if created else ""
        if command == "create":
            assert args == ("--driver=bridge", "--label", f"io.tasi.execution={DEPLOYMENT}", name)
            created.append(name)
            return identity
        assert command == "inspect" and args[-1] == identity
        return json.dumps(owned)

    monkeypatch.setattr(docker, "_docker", network)
    assert backend._egress_bridge() == backend._egress_bridge() == identity
    assert created == [name]
    owned["Labels"] = {"io.tasi.execution": "f" * 16}
    with pytest.raises(RuntimeError, match="Unexpected Docker sandbox egress network"):
        backend._egress_bridge()


def test_port_ranges_keep_hard_exclusions_separate_from_host_addresses(engine, monkeypatch):
    monkeypatch.setenv("TASI_HOST_IPV4", "192.168.12.48")
    monkeypatch.setenv("TASI_ONLINE_EXCLUDE", "192.168.100.0/24")
    engine.image["Config"]["Labels"]["io.tasi.private-endpoints"] = "1"
    backend = _backend()
    monkeypatch.setattr(backend, "_egress_bridge", lambda: "e" * 64)
    monkeypatch.setattr(docker, "_bridge_subnets", lambda: ("172.17.0.0/16",))
    calls = []
    monkeypatch.setattr(docker, "_public_link", lambda *args, **kwargs: calls.append((args, kwargs)) or ())
    policy = dict(user="agent", gpu_count=0, network=True, private_network=True,
                  private_networks=["192.168.0.0/16", "192.168.12.48:62000-62010"])
    machine = replace(MACHINE, docker=policy)
    backend.start(machine)
    assert calls == [
        ((backend.container_id(machine), backend.image, "e" * 64,
          ("192.168.100.0/24", "172.17.0.0/16"), ["192.168.0.0/16"], False),
         {"host_ips": ("192.168.12.48/32",), "endpoints": ["192.168.12.48:62000-62010"]})
    ]


def test_bridge_network_discovery_uses_only_docker_ipam(monkeypatch):
    def inventory(*args):
        if args[1] == "ls":
            assert "driver=bridge" in args
            return "a" * 64
        assert args[1:4] == ("inspect", "--format", "{{json .IPAM.Config}}")
        return '[{"Subnet":"172.17.0.0/16"},{"Subnet":"fd00::/64"}]'
    monkeypatch.setattr(docker, "_docker", inventory)
    assert docker._bridge_subnets() == ("172.17.0.0/16",)
    monkeypatch.setattr(docker, "_docker", lambda *args: "")
    with pytest.raises(RuntimeError):
        docker._bridge_subnets()


@pytest.mark.parametrize("answer", [
    None, "", "[]", "{}", json.dumps(["a" * 64, "2" * 64]), json.dumps(["1" * 64, "b" * 64]),
    json.dumps(["1" * 64, guest_limits.ARM64_CPU_IDENTITY]),
])
def test_no_fallback_without_an_independent_kernel_and_virtual_cpu(engine, answer):
    engine.probe = answer
    backend = _backend()
    assert not backend.isolation_ready
    with pytest.raises(NodeError, match="unavailable"):
        backend.start(MACHINE)
    assert not engine.containers and not engine.volumes
    assert sum(cmd[0] == "run" for cmd in engine.commands) == 1


def test_arm64_controller_accepts_the_same_cpu_architecture_but_requires_an_independent_kernel(engine, monkeypatch):
    arm64 = guest_limits.ARM64_CPU_IDENTITY
    monkeypatch.setattr(docker, "arm64_kvm", lambda: True)
    monkeypatch.setattr(docker, "kernel_identity", lambda: ["a" * 64, arm64])
    engine.probe = json.dumps(["1" * 64, arm64])
    backend = _backend()
    assert backend.isolation_ready
    for bad in (["a" * 64, arm64], ["1" * 64, "b" * 64]):
        engine.probe = json.dumps(bad)
        backend = _backend()
        assert not backend.isolation_ready
        with pytest.raises(NodeError, match="unavailable"):
            backend.start(MACHINE)
    assert not engine.containers and not engine.volumes


def test_kata_startup_probe_reports_docker_stderr_to_controller_log(engine, monkeypatch, caplog):
    def probe(*args, timeout=30):
        if args[0] == "run":
            cause = subprocess.CalledProcessError(125, args, stderr="\x1bDM: QEMU failed to start\nKVM device rejected")
            raise RuntimeError("Docker controller operation failed") from cause
        return engine(*args, timeout=timeout)

    monkeypatch.setattr(docker, "_docker", probe)
    assert not _backend().isolation_ready
    assert "QEMU failed to start KVM device rejected" in caplog.text
    assert "\x1b" not in caplog.text


def test_kata_probe_timeout_cleans_up_only_its_temporary_container(engine, monkeypatch, caplog):
    calls = []

    def run(*args, timeout=30):
        calls.append((args, timeout))
        if args[0] == "run":
            raise RuntimeError("Docker controller operation failed") from subprocess.TimeoutExpired(args, timeout)
        if args[:3] == ("container", "rm", "-f"):
            return ""
        return engine(*args, timeout=timeout)

    monkeypatch.setattr(docker, "_docker", run)
    monkeypatch.setattr(docker, "arm64_kvm", lambda: True)
    assert not _backend().isolation_ready
    (run_args, startup_timeout), (cleanup_args, cleanup_timeout) = calls[-2:]
    assert startup_timeout == 30 and cleanup_timeout == 5
    assert cleanup_args == ("container", "rm", "-f", run_args[run_args.index("--name") + 1])
    assert "Docker probe timed out after 30 seconds" in caplog.text


def test_arm64_guest_checks_configured_resources_without_an_x86_cpu_model(monkeypatch, tmp_path):
    cpu_file = tmp_path / "cpuinfo"
    cpu_file.write_text("processor : 0\nCPU implementer : 0x41\nprocessor : 1\nCPU implementer : 0x41\n")
    memory_file = tmp_path / "meminfo"
    memory_file.write_text("MemTotal: 4194304 kB\nSwapTotal: 0 kB\n")
    boot_file = tmp_path / "boot_id"
    boot_file.write_text(str(uuid.uuid4()))
    paths = {"/proc/cpuinfo": cpu_file, "/proc/meminfo": memory_file, "/proc/sys/kernel/random/boot_id": boot_file}
    monkeypatch.setattr(guest_limits, "Path", paths.__getitem__)
    monkeypatch.setattr(guest_limits, "arm64_kvm", lambda: True)
    monkeypatch.setattr(guest_limits.os, "cpu_count", lambda: 2)
    monkeypatch.setenv("TASI_VCPUS", "2")
    monkeypatch.setenv("TASI_MEMORY_MIB", "4096")
    monkeypatch.setenv("TASI_WORKSPACE_GIB", "10")
    assert guest_limits.verify_guest()[1] == guest_limits.ARM64_CPU_IDENTITY
    for content in ("MemTotal: 8388608 kB\nSwapTotal: 0 kB\n", "MemTotal: 4194304 kB\nSwapTotal: 1024 kB\n"):
        memory_file.write_text(content)
        with pytest.raises(RuntimeError, match="CPU and memory"):
            guest_limits.verify_guest()
    memory_file.write_text("MemTotal: 4194304 kB\nSwapTotal: 0 kB\n")
    cpu_file.write_text("processor : 0\nprocessor : 1\nprocessor : 2\n")
    with pytest.raises(RuntimeError, match="CPU and memory"):
        guest_limits.verify_guest()


def test_ordinary_worker_image_is_rejected_before_boot(engine):
    del engine.image["Config"]["Labels"]["io.tasi.isolation"]
    with pytest.raises(RuntimeError, match="worker"):
        _backend()
    assert not any(cmd[0] == "run" for cmd in engine.commands)


def test_per_user_boot_check_rejects_shared_kernel_restart_and_unverified_worker(engine):
    backend = _backend()
    engine.boot = "a" * 64
    with pytest.raises(RuntimeError, match="Independent"):
        backend.start(MACHINE)
    with pytest.raises(RuntimeError, match="not verified"):
        backend.container_id(MACHINE)
    backend.stop(MACHINE)
    engine.boot = "3" * 64
    backend.start(MACHINE)
    cid = backend.container_id(MACHINE)
    other = replace(MACHINE, vm_id=str(uuid.uuid4()), owner_hash="c" * 64, cid=5)
    with pytest.raises(RuntimeError, match="dedicated"):
        backend.start(other)
    assert backend.container_id(MACHINE) == cid
    engine.containers[cid]["State"]["StartedAt"] = "different"
    with pytest.raises(RuntimeError, match="not verified"):
        backend.container_id(MACHINE)


def test_shared_worker_per_user_and_persistent_volumes(engine, tmp_path):
    backend = _backend()
    node = VMNode(tmp_path, backend)
    try:
        a = node.acquire("alice", "x", "1")
        b = node.acquire("alice", "y", "2")
        c = node.acquire("bob", "x", "3")
        assert a.cid == b.cid != c.cid and len(engine.containers) == len(engine.volumes) == 2
        alice = next(m for m in engine.containers.values() if a.vm_id in m["Name"])
        assert set(alice["HostConfig"]["CapAdd"]) == {"CHOWN", "DAC_OVERRIDE", "SETUID", "SETGID", "KILL"}
        assert set(alice["HostConfig"]["Tmpfs"]) == {"/tmp", "/run"}
        volumes = set(engine.volumes)
        assert node.release(a) and node.release(b) and node.stop("alice")
        assert len(engine.containers) == 1 and node.heartbeat(c)
        d = node.acquire("alice", "x", "4", resources={"vcpus": 1, "memory_mib": 1024, "data_gib": 1})
        assert d.vm_id == a.vm_id and d.generation == 2
        new = next(m for m in engine.containers.values() if d.vm_id in m["Name"])
        assert new["Id"] != alice["Id"] and new["HostConfig"]["NanoCpus"] == 10**9
        assert new["HostConfig"]["Memory"] == new["HostConfig"]["MemorySwap"] == 1024**3
        assert new["Mounts"] == alice["Mounts"]
        assert new["Config"]["Env"] == ["TASI_VCPUS=1", "TASI_MEMORY_MIB=1024", "TASI_WORKSPACE_GIB=10",
                                        "TASI_ROOT_LAYER=", "TASI_SESSION_NETWORK=0"]
    finally:
        node.close()
    assert not engine.containers and set(engine.volumes) == volumes


def test_unknown_inventory_stale_identity_and_failed_inspection_never_remove(engine):
    backend = _backend()
    backend.start(MACHINE)
    cid = backend.container_id(MACHINE)
    backend.verify_inventory([MACHINE])
    with pytest.raises(RuntimeError, match="Untracked"):
        backend.verify_inventory([])
    for key, value in (("owner_hash", "c" * 64), ("generation", 2), ("cid", 9)):
        with pytest.raises(RuntimeError, match="identity"):
            backend.stop(replace(MACHINE, **{key: value}))
    with pytest.raises(RuntimeError, match="already exists"):
        backend.start(replace(MACHINE, vm_id=str(uuid.uuid4())))
    engine.containers[cid]["Config"]["Labels"].clear()
    with pytest.raises(RuntimeError, match="identity"):
        backend.stop(MACHINE)
    assert cid in engine.containers


def test_recovery_accepts_only_owned_worker_for_shutdown_after_image_change(engine):
    first = _backend()
    first.start(MACHINE)
    engine.image["Id"] = "sha256:" + "d" * 64
    newer = _backend()
    newer.verify_inventory([MACHINE])
    with pytest.raises(RuntimeError, match="configuration"):
        newer.container_id(MACHINE)
    newer.stop(MACHINE)
    assert not engine.containers and len(engine.volumes) == 1
    assert not newer.running(MACHINE)


def test_worker_refuses_extra_mount_or_changed_quota(engine):
    backend = _backend()
    allocated = replace(MACHINE, data_gib=7)
    backend.start(allocated)
    row = engine.containers[backend.container_id(allocated)]
    assert row["Config"]["Env"] == ["TASI_VCPUS=2", "TASI_MEMORY_MIB=4096", "TASI_WORKSPACE_GIB=7",
                                    "TASI_ROOT_LAYER=", "TASI_SESSION_NETWORK=0"]
    row["Mounts"].append({"Type": "bind", "Destination": "/unexpected"})
    with pytest.raises(RuntimeError, match="mounts"):
        backend.running(allocated)
    row["Mounts"].pop()
    engine.volumes[backend.volume_name(allocated)]["Labels"]["io.tasi.worker.data-gib"] = "15"
    with pytest.raises(RuntimeError, match="mounts"):
        backend.running(allocated)


@pytest.mark.parametrize("bad", [
    {"NetworkMode": "bridge"}, {"Privileged": True}, {"ReadonlyRootfs": False},
    {"CapAdd": ["SYS_ADMIN"]}, {"SecurityOpt": []}, {"Binds": ["other-volume"]},
    {"PidsLimit": 0}, {"Memory": 0}, {"NanoCpus": 0}, {"IpcMode": "host"},
    {"Runtime": "runc"}, {"Runtime": ""}, {"CgroupnsMode": "host"},
])
def test_controller_checks_effective_limits_before_returning_id(engine, bad):
    backend = _backend()
    backend.start(MACHINE)
    engine.containers[backend.container_id(MACHINE)]["HostConfig"].update(bad)
    with pytest.raises(RuntimeError, match="configuration"):
        backend.container_id(MACHINE)


@pytest.mark.parametrize("bad", [
    {"Options": {"type": "none", "o": "bind"}}, {"Driver": "external"}, {"Labels": {}},
])
def test_no_volume_replacement_or_implicit_creation_on_restart(engine, bad):
    backend = _backend()
    backend.start(MACHINE)
    backend.stop(MACHINE)
    assert backend.volume_gib(MACHINE) == 10
    volume = engine.volumes[backend.volume_name(MACHINE)]
    volume.update(bad)
    following = replace(MACHINE, generation=2, cid=4)
    with pytest.raises(RuntimeError, match="volume"):
        backend.start(following)
    assert not engine.containers and len(engine.volumes) == 1
    engine.volumes.clear()
    with pytest.raises(RuntimeError, match="Missing"):
        backend.start(following)
    assert not engine.volumes


def test_image_and_daemon_preflight(engine):
    for key in ("PidsLimit", "CpuCfsQuota", "MemoryLimit"):
        engine.info[key] = False
        with pytest.raises(RuntimeError, match="controllers"):
            _backend()
        engine.info[key] = True
    engine.info.update(CgroupVersion="2", SwapLimit=False)
    _backend().start(MACHINE)
    assert next(iter(engine.containers.values()))["HostConfig"]["MemorySwap"] == 0
    engine.image["Config"]["Volumes"] = {"/etc/other": {}}
    with pytest.raises(RuntimeError, match="worker"):
        _backend()
    engine.image["Config"].clear()
    with pytest.raises(RuntimeError, match="worker"):
        _backend()


def test_cli_uses_only_local_socket_and_no_inherited_environment(monkeypatch):
    def run(command, **kwargs):
        assert command == ["/usr/bin/docker", "--host", "unix:///var/run/docker.sock", "info"]
        assert kwargs["stdin"] == docker.subprocess.DEVNULL and "shell" not in kwargs
        assert set(kwargs["env"]) == {"HOME", "PATH", "LANG"}
        return SimpleNamespace(stdout="ok\n")
    monkeypatch.setattr(docker.subprocess, "run", run)
    assert docker._docker("info") == "ok"


@pytest.mark.parametrize("mode", ["kata", "docker"])
def test_approved_image_replaces_only_idle_owner_and_retains_volume(engine, tmp_path, monkeypatch, mode):
    from src.agent.vm import docker_images

    if mode == "docker":
        engine.runtime = docker.DOCKER_RUNTIME
        engine.probe = json.dumps(["a" * 64, "d" * 64])
        monkeypatch.setattr(docker, "container_identity", lambda: ["a" * 64, "c" * 64])
    backend = docker.DockerBackend("tasi-worker:trusted", DEFAULT_RESOURCES, DEPLOYMENT, sandbox_mode=mode)
    archive, image = "c" * 64, "sha256:" + "d" * 64
    monkeypatch.setattr(docker_images, "STATE", tmp_path)
    record = tmp_path / (archive + ".json")
    record.write_text(json.dumps({"archive": archive, "image": image, "worker": IMAGE, "deployment": DEPLOYMENT,
                                  "sandbox_mode": mode}))
    engine.installed[image] = {"Id": image, "Os": "linux", "Config": {"Labels": {
        "io.tasi.session-worker": "1", "io.tasi.isolation": "kata-v1", "io.tasi.archive": archive, "io.tasi.runtime": IMAGE,
    }}}
    node = VMNode(tmp_path, backend)
    try:
        bob = node.acquire("bob", "bob", "0")
        original = node.acquire("alice", "a", "1")
        before = node.machine_for_lease(original)
        assert before.image is None and node.release(original)
        current = node.acquire("alice", "b", "2", image=backend.resolve_image(archive))
        selected = node.machine_for_lease(current)
        assert selected.image == image and selected.generation == before.generation + 1
        assert backend.volume_name(before) == backend.volume_name(selected)
        live = engine.containers[backend.container_id(selected)]
        assert live["Image"] == image == live["Config"]["Labels"]["io.tasi.worker.image"]
        assert live["HostConfig"]["Runtime"] == engine.runtime
        assert live["HostConfig"]["NetworkMode"] == "none"
        if mode == "docker":
            with pytest.raises(ValueError, match="non-root agent"):
                backend._policy(replace(selected, docker={"user": "root", "network": False, "gpu_count": 0}))
        assert engine.containers[backend.container_id(node.machine_for_lease(bob))]["Image"] == IMAGE
        assert node.release(current)
        default = node.acquire("alice", "b", "3")
        assert default.generation == selected.generation + 1 and node.machine_for_lease(default).image is None
        assert len(engine.volumes) == 2 and node.heartbeat(bob)
    finally:
        node.close()


def test_vfio_allowlist_and_cuda_verification(engine, tmp_path, monkeypatch):
    monkeypatch.setenv("TASI_KATA_GPU_GROUPS", "12,17")
    backend = _backend()
    node = VMNode(tmp_path, backend)
    policy = {"user":"agent", "network":False, "gpu_count":1}
    try:
        job = node.acquire("alice", "x", "a", docker=policy)
        row, = engine.containers.values()
        assert row["HostConfig"]["Devices"] == [{"PathOnHost":"/dev/vfio/12",
            "PathInContainer":"/dev/vfio/12", "CgroupPermissions":"rw"}]
        assert any(cmd[-2:] == (docker._CUDA_PROBE, "1") for cmd in engine.commands)
        row["HostConfig"]["Devices"][0]["PathOnHost"] = "/dev/vfio/17"
        with pytest.raises(RuntimeError, match="configuration"):
            backend.running(node.machine_for_lease(job))
        node.release(job)
        engine.gpu_error = True
        with pytest.raises(NodeError, match="unavailable"):
            node.acquire("bob", "y", "b", docker=policy)
    finally:
        node.close()


@pytest.mark.parametrize("value", ["1,1", "-1", "12,", "/dev/vfio/5", "1, 3", "0:rw"])
def test_invalid_gpu_inventory_is_rejected(value):
    with pytest.raises(ValueError):
        docker._gpu_groups(value)


def test_controller_does_not_start_unapproved_image_even_with_worker_label(engine, tmp_path, monkeypatch):
    backend = _backend()
    image = "sha256:" + "e" * 64
    engine.installed[image] = {"Id": image, "Os": "linux", "Config": {"Labels": {
        "io.tasi.session-worker": "1", "io.tasi.isolation": "kata-v1", "io.tasi.archive": "c" * 64, "io.tasi.runtime": IMAGE,
    }}}
    monkeypatch.setattr(backend, "resolve_image", lambda _: "sha256:" + "1" * 64)
    node = VMNode(tmp_path, backend)
    try:
        with pytest.raises(NodeError, match="image"):
            node.acquire("alice", "a", "1", image=image)
        assert not engine.containers
        assert not any(args[:2] == ("container", "create") for args in engine.commands)
        assert node.acquire("alice", "a", "2").generation == 2
        assert len(engine.volumes) == 1
    finally:
        node.close()
