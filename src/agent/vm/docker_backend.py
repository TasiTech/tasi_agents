"""Docker lifecycle for the private controller. Never imported by a session worker."""
from __future__ import annotations

from contextlib import contextmanager
from functools import cache
import ipaddress
import json
import logging
import os
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import threading
import uuid

from .guest_limits import ARM64_CPU_IDENTITY, arm64_kvm, container_identity, kernel_identity
from .hypervisor import Machine
from .node import NodeError
from .resources import validate_docker, validate_resources


DOCKER = ("/usr/bin/docker", "--host", "unix:///var/run/docker.sock")
KATA_RUNTIME = "io.containerd.kata.v2"
KATA_ARGS = ("--runtime=" + KATA_RUNTIME, "--cgroupns=private", "--hostname=tasi-sandbox")
DOCKER_RUNTIME = "runc"
DOCKER_ARGS = ("--runtime=" + DOCKER_RUNTIME, *KATA_ARGS[1:])
ISOLATION = "kata-v1"
_PREFIX = "io.tasi.worker."
_WORKER = "io.tasi.session-worker"
_IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")
_CONTAINER_ID = re.compile(r"[0-9a-f]{64}")
_CAPS = ("CHOWN", "DAC_OVERRIDE", "SETUID", "SETGID", "KILL")
_TMPFS = {
    "/tmp": "rw,nosuid,nodev,size=256m,mode=1777",
    "/run": "rw,nosuid,nodev,noexec,size=16m,mode=0700",
}
_COMMAND = ["-I", "-B", "/opt/tasi/session_manager.py"]
_PROXY = ["-I", "-B", "/opt/tasi/public_proxy.py"]
_RUNC_ROOT_LABEL = "io.tasi.runc-root"
_SECCOMP_DEFAULT = "moby-24.0.9-seccomp.json"
_NO_NEW_PRIVILEGES = {"no-new-privileges:true", "no-new-privileges"}


@cache
def _root_seccomp():
    profile = json.loads(Path(__file__).with_name(_SECCOMP_DEFAULT).read_text(encoding="utf-8"))
    # Only the pre-execution launcher needs these calls. The worker stacks
    # another filter that permanently blocks mounts and namespace changes.
    profile["syscalls"].append({
        "names": ["unshare"], "action": "SCMP_ACT_ALLOW",
        "args": [{"index": 0, "value": 0x38020000, "op": "SCMP_CMP_EQ"}],
    })
    for flags in (6, 14, 4096, 4135, 278528):
        profile["syscalls"].append({
            "names": ["mount"], "action": "SCMP_ACT_ALLOW",
            "args": [{"index": 3, "value": flags, "op": "SCMP_CMP_EQ"}],
        })
    return profile


@contextmanager
def _security_options(root_sessions):
    options = ["--security-opt=no-new-privileges:true"]
    if not root_sessions:
        yield options
        return
    with tempfile.TemporaryDirectory(prefix="tasi-seccomp-") as folder:
        path = Path(folder) / "profile.json"
        path.write_text(json.dumps(_root_seccomp(), separators=(",", ":")), encoding="utf-8")
        yield [*options, "--security-opt=seccomp=" + str(path)]


def _matches_security(security, root_sessions):
    if len(security & _NO_NEW_PRIVILEGES) != 1:
        return False
    remaining = security - _NO_NEW_PRIVILEGES
    if not root_sessions:
        return not remaining
    if len(remaining) != 1:
        return False
    value = next(iter(remaining))
    try:
        return value.startswith("seccomp=") and json.loads(value[8:]) == _root_seccomp()
    except ValueError:
        return False


def _exclusions(value):
    if not value:
        return ()
    return tuple(str(ipaddress.IPv4Network(entry.strip())) for entry in value.split(","))


def _bridge_subnets():
    """Never route sandbox requests to the Docker host or its other containers."""
    ids = _docker("network", "ls", "--filter", "driver=bridge", "--no-trunc", "--quiet").splitlines()
    if not ids or not all(_CONTAINER_ID.fullmatch(identity) for identity in ids):
        raise RuntimeError("Docker bridge inventory unavailable")
    data = _docker("network", "inspect", "--format", "{{json .IPAM.Config}}", *ids).splitlines()
    if len(data) != len(ids):
        raise RuntimeError("Incomplete Docker bridge inventory")
    ranges = []
    for row in data:
        for config in json.loads(row) or []:
            if config.get("Subnet"):
                subnet = ipaddress.ip_network(config["Subnet"])
                if subnet.version == 4:
                    ranges.append(str(subnet))
    if not ranges:
        raise RuntimeError("Missing Docker bridge subnets")
    return tuple(ranges)


def _gpu_groups(value):
    if not value:
        return ()
    if not re.fullmatch(r"(?:0|[1-9][0-9]{0,8})(?:,(?:0|[1-9][0-9]{0,8})){0,63}", value):
        raise ValueError("Invalid VFIO group list")
    groups = tuple(map(int, value.split(",")))
    if len(set(groups)) != len(groups):
        raise ValueError("Duplicate VFIO groups")
    return groups


def _devices(groups):
    return [{"PathOnHost": f"/dev/vfio/{g}", "PathInContainer": f"/dev/vfio/{g}",
             "CgroupPermissions": "rw"} for g in groups]


_CUDA_PROBE = """import ctypes, sys
driver = ctypes.CDLL('libcuda.so.1')
count = ctypes.c_int()
if driver.cuInit(0) or driver.cuDeviceGetCount(ctypes.byref(count)) or count.value != int(sys.argv[1]):
    raise SystemExit('Kata GPU verification failed')
"""


def _close_link(procs):
    for proc in procs:
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


def _public_link(cid, image, network, blocked, allowed=(), ssh=False, *, host_ips=(), endpoints=()):
    """Connect a loopback-only guest listener to a disposable, mount-free proxy.

    No worker has a route, and the controller never parses network traffic.
    Only the trusted default worker image can serve as the egress gateway.
    """
    env = {"HOME": "/nonexistent", "PATH": "/usr/bin:/bin", "LANG": "C"}
    procs = []
    try:
        guest, gateway = socket.socketpair()
        with guest, gateway:
            for pipe, args in (
                (gateway, ["run", "-i", "--rm", "--pull=never", "--network=" + network,
                           "--label=io.tasi.egress=" + cid, "--read-only", "--cap-drop=ALL",
                           "--security-opt=no-new-privileges", "--no-healthcheck", "--log-driver=none",
                           "--user=65534:65534", "--pids-limit=48", "--memory=128m", "--cpus=0.5",
                           "--entrypoint=/usr/local/bin/python3.12", image, *_PROXY, "gateway", *blocked,
                           *("--private=" + network for network in allowed),
                           *("--host=" + address for address in host_ips),
                           *("--private-endpoint=" + endpoint for endpoint in endpoints),
                           *(["--ssh"] if ssh else [])]),
                (guest, ["exec", "-i", "--user", "65534:65534", cid, "/usr/local/bin/python3.12",
                         *_PROXY, "guest"]),
            ):
                procs.append(subprocess.Popen([*DOCKER, *args], env=env, stdin=pipe, stdout=pipe,
                                              stderr=subprocess.DEVNULL, close_fds=True))
        # Test the whole path without accessing an external resource. A local
        # destination must be denied by the remote end before we admit users.
        _docker("exec", "--user", "65534:65534", cid, "python", *_PROXY, "probe")
        return procs
    except BaseException:
        _close_link(procs)
        raise


def _limits(size):
    return [f"TASI_VCPUS={size['vcpus']}", f"TASI_MEMORY_MIB={size['memory_mib']}",
            f"TASI_WORKSPACE_GIB={size['data_gib']}"]


def _docker(*args: str, timeout: int = 30) -> str:
    # No shell, inherited context, client plugins, proxy configuration or stdin.
    try:
        result = subprocess.run(
            [*DOCKER, *args], check=True, timeout=timeout, text=True,
            env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C"},
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError("Docker controller operation failed") from exc
    return result.stdout.strip()


def _inspect(kind: str, identity: str) -> dict:
    return json.loads(_docker(kind, "inspect", "--format", "{{json .}}", identity))


def _ids(*filters: str) -> list[str]:
    flags = [part for query in filters for part in ("--filter", query)]
    ids = _docker("container", "ls", "--all", "--quiet", "--no-trunc", *flags).splitlines()
    if not all(_CONTAINER_ID.fullmatch(value) for value in ids):
        raise RuntimeError("Invalid Docker container inventory")
    return ids


def _labels(values: dict) -> list[str]:
    return [part for key, value in values.items() for part in ("--label", f"{key}={value}")]


class DockerBackend:
    """One disposable supervisor per user, with a distinct persistent named volume."""

    def __init__(self, image: str, resources: dict, deployment: str, *, sandbox_mode="kata", allow_native=True):
        self.resources = validate_resources(resources)
        if sandbox_mode not in {"kata", "docker"}:
            raise ValueError("Invalid sandbox mode")
        self.sandbox_mode = sandbox_mode
        self.runtime = KATA_RUNTIME if sandbox_mode == "kata" else DOCKER_RUNTIME
        self.runtime_args = KATA_ARGS if sandbox_mode == "kata" else DOCKER_ARGS
        if not isinstance(deployment, str) or not re.fullmatch("[a-f0-9]{16}", deployment):
            raise ValueError("Invalid Docker deployment identifier")
        if not isinstance(image, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9./_:@-]{0,511}", image):
            raise ValueError("Invalid worker image reference")
        self.deployment = deployment
        self.blocked = _exclusions(os.getenv("TASI_ONLINE_EXCLUDE", ""))
        self.host_ips = _exclusions(os.getenv("TASI_HOST_IPV4", ""))
        self.gpu_groups = _gpu_groups(os.getenv("TASI_KATA_GPU_GROUPS", "")) if sandbox_mode == "kata" else ()
        self.docker_capabilities = {
            "gpu_count": len(self.gpu_groups), "network": bool(self.host_ips),
            "private_network": bool(self.host_ips),
            "defaults": {"user": "agent", "network": False, "gpu_count": 0},
        }
        self._links = {}
        self._prefix = f"tasi-worker-{deployment}-"
        info = json.loads(_docker("info", "--format", "{{json .}}"))
        if (info.get("OSType") != "linux" or info.get("CgroupVersion") not in ("1", "2")
                or info.get("CgroupDriver") in (None, "", "none")
                or not all(info.get(key) for key in ("MemoryLimit", "CpuCfsQuota", "PidsLimit"))):
            raise RuntimeError("Docker worker CPU, memory and PID controllers are required")
        self._swap_limit = bool(info.get("SwapLimit"))
        self.image = self._worker_image(image)
        self._guests = {}
        self._lock = threading.Lock()
        self._network_lock = threading.Lock()
        self.isolation_ready = self._preflight()
        self.native_ready = allow_native and sandbox_mode == "kata" and self.isolation_ready and self._preflight(native=True)
        if self._root_worker_version == "2":
            self.docker_capabilities["root"] = self.isolation_ready and self._preflight(root_sessions=True)

    def _preflight(self, *, native=False, root_sessions=False) -> bool:
        # Check the selected runtime in a disposable worker without user volumes.
        probe = "tasi-" + self.sandbox_mode + "-probe-" + uuid.uuid4().hex
        try:
            self._host = container_identity() if self.sandbox_mode == "docker" else kernel_identity()
            if root_sessions:
                user, command = "10001:10001", "runc-root-probe"
            else:
                user, command = "65534:65534", "native-probe" if native else "probe"
            with _security_options(root_sessions) as security:
                answer = _docker(
                    "run", "--name", probe, "--rm", "--pull=never", *self.runtime_args, "--network=none", "--read-only",
                    "--ipc=private", "--cap-drop=ALL", *security,
                    "--user=" + user, "--pids-limit=128", "--no-healthcheck", "--log-driver=none",
                    f"--cpus={self.resources['vcpus']}", f"--memory={self.resources['memory_mib']}m",
                    *("--env=" + item for item in _limits(self.resources)),
                    *self._runtime_env("--env="),
                    "--tmpfs=/tmp:rw,nosuid,nodev,size=16m,mode=1777",
                    "--entrypoint", "python", self.image, *_COMMAND, command)
            self._check_identity(answer)
        except (OSError, ValueError, RuntimeError) as exc:
            detail = str(exc)
            cause = exc.__cause__
            if isinstance(cause, subprocess.CalledProcessError):
                detail = cause.stderr or f"Docker probe exited with status {cause.returncode}"
            elif isinstance(cause, subprocess.TimeoutExpired):
                detail = f"Docker probe timed out after {cause.timeout} seconds"
                try:
                    _docker("container", "rm", "-f", probe, timeout=5)
                except RuntimeError:
                    detail += f". Check temporary probe {probe} in the Docker inventory"
            # This probe uses the trusted built-in image without any user data.
            # Keep details in the controller log, not in the API response.
            detail = " ".join("".join(ch if ch.isprintable() else " " for ch in detail[-2000:]).split())
            mode = "runc root session" if root_sessions else "Native sandbox" if native else self.sandbox_mode + " sandbox"
            logging.getLogger(__name__).warning("%s preflight failed: %s", mode, detail)
            return False
        return True

    def _check_identity(self, answer):
        identity = json.loads(answer)
        if (not isinstance(identity, list) or len(identity) != 2
                or not all(isinstance(v, str) and _CONTAINER_ID.fullmatch(v) for v in identity)):
            raise RuntimeError("Invalid sandbox identity")
        if self.sandbox_mode == "docker":
            if identity[0] != self._host[0] or identity[1] == self._host[1]:
                raise RuntimeError("Expected a private PID namespace on the Docker host")
            return identity[1]
        if identity[0] == self._host[0]:
            raise RuntimeError("Independent guest kernel required")
        if arm64_kvm():
            if identity[1] != ARM64_CPU_IDENTITY:
                raise RuntimeError("Expected an ARM64 Kata guest")
        elif identity[1] in (self._host[1], ARM64_CPU_IDENTITY):
            raise RuntimeError("Independent virtual CPU required")
        return identity[0]

    def _size(self, machine):
        return {key: getattr(machine, key) or self.resources[key] for key in self.resources}

    def _runtime_env(self, prefix=""):
        return [prefix + "TASI_CONTAINER_RUNTIME=runc"] if self.sandbox_mode == "docker" else []

    def _environment(self, machine):
        values = [*_limits(self._size(machine)), *self._runtime_env()]
        policy = self._policy(machine)
        root = policy["user"] == "root"
        version = self._root_worker_version
        needs_layer = root and (self.sandbox_mode == "kata" or version == "2")
        layer = (machine.image or self.image)[7:] if needs_layer else ""
        values.extend(["TASI_ROOT_LAYER=" + layer, "TASI_SESSION_NETWORK=" + str(int(policy["network"]))])
        if self.sandbox_mode == "docker" and root:
            values.append("TASI_RUNC_ROOT=" + version)
        if policy.get("private_network"):
            values.append("TASI_SESSION_PRIVATE=1")
        if policy.get("ssh"):
            values.append("TASI_SESSION_SSH=1")
        return values

    def _policy(self, machine):
        policy = validate_docker(machine.docker or self.docker_capabilities["defaults"], self.docker_capabilities)
        if not set(machine.gpu_groups).issubset(self.gpu_groups):
            raise NodeError("resources")
        return policy

    def recycle_after_run(self, machine: Machine) -> bool:
        # Older worker images clean up UID 0 jobs at the container boundary.
        return self._root_worker_version == "1" and (machine.docker or {}).get("user") == "root"

    def _root_sessions(self, machine: Machine) -> bool:
        return self._root_worker_version == "2" and self._policy(machine)["user"] == "root"

    def _worker_image(self, image: str, *, custom=False) -> str:
        metadata = _inspect("image", image)
        config = metadata.get("Config") or {}
        identity = metadata.get("Id", "")
        labels = config.get("Labels") or {}
        if (metadata.get("Os") != "linux" or config.get("Volumes") or config.get("OnBuild")
                or labels.get(_WORKER) != "1"
                or labels.get("io.tasi.isolation") != ISOLATION
                or not _IMAGE_ID.fullmatch(identity)
                or (_IMAGE_ID.fullmatch(image) and image != identity)):
            raise RuntimeError("Expected a preinstalled TASI session worker without implicit volumes")
        # Only the deployment worker runs the gateway. Older versions cannot
        # accept --ssh, even when the selected filesystem has an SSH client.
        if not custom:
            version = labels.get(_RUNC_ROOT_LABEL, "") if self.sandbox_mode == "docker" else ""
            self._root_worker_version = version if version in {"1", "2"} else ""
            self.docker_capabilities["ssh"] = self.docker_capabilities["network"] and labels.get("io.tasi.ssh-proxy") == "1"
            self.docker_capabilities["private_endpoints"] = (
                self.docker_capabilities["network"] and labels.get("io.tasi.private-endpoints") == "1")
            if self.sandbox_mode == "docker":
                self.docker_capabilities["root"] = self._root_worker_version == "1"
        # A queued job can outlive a change to the approved local mapping.
        if custom and (labels.get("io.tasi.runtime") != self.image
                       or self.resolve_image(labels.get("io.tasi.archive")) != identity):
            raise NodeError("image")
        return identity

    def _egress_bridge(self) -> str:
        """Keep the proxy off the application network and Docker's default bridge."""
        name = "tasi-execution-egress-" + self.deployment
        label = "io.tasi.execution"
        with self._network_lock:
            found = _docker("network", "ls", "--no-trunc", "--quiet", "--filter", f"name=^{name}$").splitlines()
            if len(found) > 1:
                raise RuntimeError("Multiple Docker networks match the sandbox egress bridge")
            identity = found[0] if found else _docker(
                "network", "create", "--driver=bridge", "--label", f"{label}={self.deployment}", name)
            if not _CONTAINER_ID.fullmatch(identity):
                raise RuntimeError("Invalid Docker egress network ID")
            network = _inspect("network", identity)
            if (network["Id"] != identity or network["Name"] != name
                    or network["Driver"] != "bridge" or network["Scope"] != "local"
                    or network["Internal"] or network["EnableIPv6"]
                    or (network.get("Labels") or {}).get(label) != self.deployment):
                raise RuntimeError("Unexpected Docker sandbox egress network")
        return identity

    def resolve_image(self, archive_id: str) -> str:
        from .docker_images import resolve_image
        return resolve_image(self, archive_id)

    def name(self, machine: Machine) -> str:
        return self._prefix + machine.vm_id

    def volume_name(self, machine: Machine) -> str:
        return self.name(machine) + "-data"

    def _owner(self, machine: Machine) -> dict:
        return {_PREFIX + "deployment": self.deployment, _PREFIX + "vm-id": machine.vm_id,
                _PREFIX + "owner": machine.owner_hash}

    def _identity(self, machine: Machine) -> dict:
        return {**self._owner(machine), _PREFIX + "generation": str(machine.generation),
                _PREFIX + "cid": str(machine.cid),
                _PREFIX + "data-gib": str(machine.data_gib or self.resources["data_gib"])}

    def volume_gib(self, machine: Machine) -> int:
        """The label records allocation. The controller enforces storage separately."""
        name = self.volume_name(machine)
        volume = _inspect("volume", name)
        labels = volume.get("Labels") or {}
        size = labels.get(_PREFIX + "data-gib", "")
        if (volume.get("Name") != name or volume.get("Driver") != "local"
                or volume.get("Scope") != "local" or volume.get("Options")
                or any(labels.get(k) != v for k, v in self._owner(machine).items())
                or not re.fullmatch("[1-9][0-9]{0,3}", size)):
            raise RuntimeError("Unrecognized or unsafe Docker worker volume")
        return validate_resources({**self.resources, "data_gib": int(size)})["data_gib"]

    def _prepare_volume(self, machine: Machine):
        name = self.volume_name(machine)
        size = machine.data_gib or self.resources["data_gib"]
        names = _docker("volume", "ls", "--quiet", "--filter", "name=" + name).splitlines()
        if name not in names:
            if machine.generation != 1:
                raise RuntimeError("Missing user volume. Restore it before restarting")
            labels = {**self._owner(machine), _PREFIX + "data-gib": str(size)}
            _docker("volume", "create", "--driver", "local", *_labels(labels), name)
        if self.volume_gib(machine) != size or _ids("volume=" + name):
            raise RuntimeError("Docker worker volume size mismatch or volume already in use")

    def _owned(self, machine: Machine, container_id: str) -> dict:
        # A previous image may still be running during a deployment upgrade.
        # It can only be stopped, never reused for a new session.
        row = _inspect("container", container_id)
        labels = row["Config"].get("Labels") or {}
        if (row.get("Id") != container_id or row.get("Name") != "/" + self.name(machine)
                or labels.get(_WORKER) != "1"
                or not _IMAGE_ID.fullmatch(row.get("Image", ""))
                or (machine.image is not None and row["Image"] != machine.image)
                or labels.get(_PREFIX + "image") != row["Image"]
                or any(labels.get(k) != v for k, v in self._identity(machine).items())):
            raise RuntimeError("Unexpected Docker worker identity")
        return row

    def _lookup(self, machine: Machine) -> dict | None:
        ids = _ids("name=^/" + self.name(machine) + "$")
        if len(ids) > 1:
            raise RuntimeError("Ambiguous Docker worker identity")
        return self._owned(machine, ids[0]) if ids else None

    def verify_inventory(self, known: list[Machine]):
        by_name = {"/" + self.name(machine): machine for machine in known}
        found = set(_ids("label=" + _PREFIX + "deployment=" + self.deployment))
        found.update(_ids("name=^/" + self._prefix))
        for container_id in found:
            name = _docker("container", "inspect", "--format", "{{.Name}}", container_id)
            if name not in by_name:
                raise RuntimeError("Untracked Docker worker on this deployment")
            self._owned(by_name[name], container_id)

    def _verify(self, machine: Machine, row: dict):
        config, host = row["Config"], row["HostConfig"]
        image = machine.image or self.image
        memory = (machine.memory_mib or self.resources["memory_mib"]) * 1024**2
        cpu = (machine.vcpus or self.resources["vcpus"]) * 10**9
        data_gib = machine.data_gib or self.resources["data_gib"]
        caps = {cap.removeprefix("CAP_") for cap in host.get("CapAdd") or ()}
        security = set(host.get("SecurityOpt") or ())
        managed = ("TASI_ROOT_LAYER=", "TASI_RUNC_ROOT=", "TASI_SESSION_NETWORK=", "TASI_SESSION_PRIVATE=", "TASI_SESSION_SSH=",
                   "TASI_VCPUS=", "TASI_MEMORY_MIB=", "TASI_WORKSPACE_GIB=", "TASI_CONTAINER_RUNTIME=")
        actual = sorted(v for v in config.get("Env") or () if v.startswith(managed))
        if (row["Image"] != image or config.get("Image") != image
                or config.get("Entrypoint") != ["python"] or config.get("Cmd") != _COMMAND
                or config.get("User") != "0:0" or config.get("WorkingDir") != "/opt/tasi"
                or host.get("Runtime") != self.runtime or host.get("CgroupnsMode") != "private"
                or config.get("Hostname") != "tasi-sandbox"
                or actual != sorted(self._environment(machine))
                or host.get("Privileged") or not host.get("ReadonlyRootfs") or host.get("Init")
                or host.get("NetworkMode") != "none" or host.get("IpcMode") != "private"
                or (host.get("Devices") or []) != _devices(machine.gpu_groups)
                or any(host.get(key) for key in ("Binds", "VolumesFrom", "DeviceRequests",
                                                 "DeviceCgroupRules", "PidMode", "UTSMode", "UsernsMode"))
                or caps != set(_CAPS) or host.get("CapDrop") != ["ALL"]
                or not _matches_security(security, self._root_sessions(machine))
                or host.get("Tmpfs") != _TMPFS or host.get("PidsLimit") != 256
                or host.get("Memory") != memory or (self._swap_limit and host.get("MemorySwap") != memory)
                or host.get("NanoCpus") != cpu or host["RestartPolicy"].get("Name") != "no"):
            raise RuntimeError("Unexpected Docker worker configuration")
        mounts = [m for m in row["Mounts"] if not (
            m.get("Type") == "tmpfs" and m.get("Destination") in _TMPFS)]
        if (len(mounts) != 1 or mounts[0].get("Type") != "volume" or mounts[0].get("Driver") != "local"
                or mounts[0].get("Name") != self.volume_name(machine)
                or mounts[0].get("Destination") != "/sessions" or not mounts[0].get("RW")
                or self.volume_gib(machine) != data_gib):
            raise RuntimeError("Unexpected Docker worker mounts")

    def start(self, machine: Machine):
        if not self.isolation_ready:
            raise NodeError("unavailable")
        if self._lookup(machine) or _ids("label=" + _PREFIX + "deployment=" + self.deployment,
                                        "label=" + _PREFIX + "owner=" + machine.owner_hash):
            raise RuntimeError("Docker worker already exists")
        self._prepare_volume(machine)
        image = self.image
        if machine.image is not None:
            try:
                image = self._worker_image(machine.image, custom=True)
            except (OSError, TypeError, ValueError, RuntimeError) as exc:
                raise NodeError("image") from exc
        labels = {**self._identity(machine), _PREFIX + "image": image}
        memory = str(machine.memory_mib or self.resources["memory_mib"]) + "m"
        with _security_options(self._root_sessions(machine)) as security:
            cid = _docker(
                "container", "create", "--name", self.name(machine), *_labels(labels),
                "--pull=never", *self.runtime_args, "--network=none", "--ipc=private", "--read-only", "--init=false",
                "--restart=no", "--log-driver=none", "--no-healthcheck", "--user=0:0",
                *("--env=" + item for item in self._environment(machine)),
                *(f"--device=/dev/vfio/{g}:/dev/vfio/{g}:rw" for g in machine.gpu_groups),
                "--workdir=/opt/tasi", "--cap-drop=ALL", *("--cap-add=" + cap for cap in _CAPS),
                *security, "--pids-limit=256",
                "--cpus=" + str(machine.vcpus or self.resources["vcpus"]), "--memory=" + memory,
                *(["--memory-swap=" + memory] if self._swap_limit else []),
                *(f"--tmpfs={path}:{opts}" for path, opts in _TMPFS.items()),
                "--mount", f"type=volume,src={self.volume_name(machine)},dst=/sessions,volume-nocopy",
                "--entrypoint", "python", image, *_COMMAND,
            )
        if not _CONTAINER_ID.fullmatch(cid):
            raise RuntimeError("Invalid Docker create response")
        self._verify(machine, self._owned(machine, cid))
        _docker("container", "start", cid)
        # The session manager accepts only the controller's root-only bridge.
        # No user input is sent until this particular VM has passed its checks.
        row = self._owned(machine, cid)
        self._verify(machine, row)
        stamp = row["State"]["StartedAt"]
        boot = self._check_identity(_docker(
            "exec", "--user", "65534:65534", cid, "python", *_COMMAND, "probe"))
        if machine.gpu_groups:
            # Check exactly the assigned number of CUDA devices in this guest.
            _docker("exec", "--user", "65534:65534", cid, "python", "-I", "-B",
                    "-c", _CUDA_PROBE, str(len(machine.gpu_groups)))
        policy = self._policy(machine)
        if policy["network"]:
            allowed = policy["private_networks"] if policy.get("private_network") else ()
            network = self._egress_bridge()
            bridges = _bridge_subnets()
            endpoints = [entry for entry in allowed if ":" in entry]
            if endpoints:
                ranges = [entry for entry in allowed if ":" not in entry]
                self._links[cid] = _public_link(cid, self.image, network, self.blocked + bridges,
                                                ranges, policy.get("ssh", False),
                                                host_ips=self.host_ips, endpoints=endpoints)
            else:
                self._links[cid] = _public_link(cid, self.image, network, self.blocked + self.host_ips + bridges,
                                                allowed, policy.get("ssh", False))
        with self._lock:
            if not stamp or any(boot == other for _, other in self._guests.values()):
                raise RuntimeError("Expected a dedicated guest for this user")
            self._guests[cid] = (stamp, boot)

    def _active(self, machine: Machine) -> str | None:
        row = self._lookup(machine)
        if row is None or not row["State"]["Running"]:
            return None
        self._verify(machine, row)
        with self._lock:
            checked = self._guests.get(row["Id"])
            if self._policy(machine)["network"] and (row["Id"] not in self._links
                                 or any(p.poll() is not None for p in self._links[row["Id"]])):
                raise RuntimeError("Public proxy is unavailable")
            if not self.isolation_ready or not checked or checked[0] != row["State"].get("StartedAt"):
                raise RuntimeError("Docker worker isolation not verified for this boot")
        if row["State"].get("Status") != "running":
            raise RuntimeError("Docker worker is not ready")
        return row["Id"]

    def running(self, machine: Machine) -> bool:
        return self._active(machine) is not None

    def container_id(self, machine: Machine) -> str:
        identity = self._active(machine)
        if identity is None:
            raise RuntimeError("Docker worker is not running")
        return identity

    def stop(self, machine: Machine):
        row = self._lookup(machine)
        if row is not None:
            cid = row["Id"]
            if row["State"]["Running"]:
                _docker("container", "stop", "--time", "8", cid)
            _close_link(self._links.pop(cid, ()))
            # Never remove volumes or follow a mutable name for destructive actions.
            _docker("container", "rm", cid)
            with self._lock:
                self._guests.pop(cid, None)
            if self._lookup(machine) is not None:
                raise RuntimeError("Docker worker shutdown could not be confirmed")
