"""Host-side KVM driver. Only VMNode imports this on the dedicated executor."""

from __future__ import annotations

import hashlib
import os
import re
import stat
import subprocess
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from .resources import DEFAULT_RESOURCES, validate_docker, validate_resources


def valid_image_id(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch("sha256:[0-9a-f]{64}", value) is not None


@dataclass(frozen=True)
class Machine:
    vm_id: str
    generation: int
    cid: int
    owner_hash: str
    vcpus: int | None = None
    memory_mib: int | None = None
    data_gib: int | None = None
    image: str | None = None
    docker: dict | None = field(default=None, hash=False)
    gpu_groups: tuple[int, ...] = ()

    def __post_init__(self):
        if (str(uuid.UUID(self.vm_id)) != self.vm_id or self.generation < 1
                or not 3 <= self.cid < 2**32 - 1 or not re.fullmatch("[0-9a-f]{64}", self.owner_hash)):
            raise ValueError("Invalid VM identity")
        if any(getattr(self, key) is not None for key in DEFAULT_RESOURCES):
            validate_resources({key: getattr(self, key) for key in DEFAULT_RESOURCES})
        if self.image is not None and not valid_image_id(self.image):
            raise ValueError("Expected an immutable Docker image ID")
        if self.docker is not None:
            validate_docker(self.docker)
        if (len(self.gpu_groups) != (self.docker or {}).get("gpu_count", 0)
                or len(set(self.gpu_groups)) != len(self.gpu_groups)
                or any(type(i) is not int or not 0 <= i < 2**31 for i in self.gpu_groups)):
            raise ValueError("Invalid GPU allocation")


class Backend(Protocol):
    """Exceptions mean unknown status; False from running means confirmed absent."""

    resources: dict

    def verify_inventory(self, known: list[Machine]) -> None: ...
    def volume_gib(self, machine: Machine) -> int: ...
    def start(self, machine: Machine) -> None: ...
    def running(self, machine: Machine) -> bool: ...
    def stop(self, machine: Machine) -> None: ...


_TAG = "{urn:tasi:vm:1}identity"
_PREFIX = "tasi-vm-"
_GIB = 1024**3
# A single x86-64-v2 guest ABI. An omitted vendor_id inherits the host vendor.
_CPU_MODEL = "Nehalem-IBRS"
_CPU_VENDOR = "GenuineIntel"


def _matches_cpu(xml: ET.Element, vcpus: int) -> bool:
    """Check live XML before leasing a new or warm guest. Libvirt can add features."""
    cpu = xml.find("cpu")
    if (cpu is None or cpu.get("mode") != "custom" or cpu.get("match") != "exact"
            or cpu.get("check") != "full"):
        return False
    model = cpu.find("model")
    topology = cpu.find("topology")
    return (model is not None and model.text == _CPU_MODEL
            and model.get("fallback") == "forbid" and model.get("vendor_id") == _CPU_VENDOR
            and topology is not None and topology.get("cores") == str(vcpus)
            and topology.get("sockets") == topology.get("threads") == "1"
            and topology.get("dies", "1") == topology.get("clusters", "1") == "1"
            and cpu.find("cache[@mode='passthrough']") is None
            and cpu.find("maxphysaddr[@mode='passthrough']") is None)


class LibvirtBackend:
    """Transient KVM domains with one persistent raw data volume per UUID."""

    def __init__(self, template: str | Path, template_sha256: str, disk_dir: str | Path,
                 *, vcpus: int = DEFAULT_RESOURCES["vcpus"], memory_mib: int = DEFAULT_RESOURCES["memory_mib"],
                 data_gib: int = DEFAULT_RESOURCES["data_gib"]):
        if not re.fullmatch("[0-9a-f]{64}", template_sha256):
            raise ValueError("Invalid trusted template digest")
        self.template = Path(template).resolve(strict=True)
        self.template_sha256 = template_sha256
        self.disk_dir = Path(disk_dir).resolve(strict=True)
        self.resources = validate_resources({"vcpus": vcpus, "memory_mib": memory_mib, "data_gib": data_gib})
        if not self.disk_dir.is_dir() or not self.template.is_file():
            raise ValueError("Provision a local disk directory and a raw boot template")
        for path in (self.disk_dir, self.template):
            info = path.stat()
            if os.name == "posix" and (info.st_uid not in {0, os.geteuid()} or info.st_mode & 0o022):
                raise ValueError("VM storage and template must be administrator-controlled")
        self._verify_template()

    def _verify_template(self):
        version = self._version()
        with self.template.open("rb") as stream:
            if (hashlib.file_digest(stream, "sha256").hexdigest() != self.template_sha256
                    or version != self._version()):
                raise ValueError("VM template digest mismatch")
        self._template_version = version

    def _version(self):
        st = self.template.stat()
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    @staticmethod
    @contextmanager
    def _connection():
        import libvirt  # Linux execution node dependency only

        conn = libvirt.open("qemu:///system")
        try:
            yield conn
        finally:
            conn.close()

    @staticmethod
    def _identity(domain, machine: Machine):
        xml = ET.fromstring(domain.XMLDesc(0))
        meta = xml.find("metadata/" + _TAG)
        if (domain.name() != _PREFIX + machine.vm_id or domain.UUIDString() != machine.vm_id
                or domain.isPersistent() or meta is None
                or meta.get("owner") != machine.owner_hash
                or meta.get("generation") != str(machine.generation)
                or xml.find("devices/vsock/cid[@address='%d']" % machine.cid) is None):
            raise RuntimeError("Unexpected VM identity; refusing lifecycle operation")
        return xml

    def verify_inventory(self, known: list[Machine]):
        # Never adopt or delete an unknown domain after loss/restoration of the ledger.
        by_id = {m.vm_id: m for m in known}
        with self._connection() as conn:
            for domain in conn.listAllDomains():
                if domain.name().startswith(_PREFIX) or domain.UUIDString() in by_id:
                    machine = by_id.get(domain.UUIDString())
                    if machine is None:
                        raise RuntimeError("Untracked VM on this executor")
                    self._identity(domain, machine)

    def _lookup(self, conn, machine):
        for domain in conn.listAllDomains():
            if domain.name() == _PREFIX + machine.vm_id or domain.UUIDString() == machine.vm_id:
                xml = self._identity(domain, machine)
                return domain, xml
        return None, None

    def _paths(self, machine: Machine):
        return (self.disk_dir / (machine.vm_id + ".qcow2"),
                self.disk_dir / (machine.vm_id + ".data.raw"))

    def volume_gib(self, machine: Machine) -> int:
        """Read only the host file metadata, including when upgrading a legacy ledger."""
        info = self._paths(machine)[1].lstat()
        size, remainder = divmod(info.st_size, _GIB)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or remainder:
            raise RuntimeError("Unexpected user volume")
        return validate_resources({**self.resources, "data_gib": size})["data_gib"]

    @staticmethod
    def _run(*argv):
        subprocess.run(argv, check=True, timeout=120, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def _prepare_disks(self, machine):
        if self._version() != self._template_version:
            # Host security labelling may update ctime without changing content.
            self._verify_template()
        system, data = self._paths(machine)
        data_gib = machine.data_gib or self.resources["data_gib"]
        with tempfile.TemporaryDirectory(dir=self.disk_dir) as stage:
            if not os.path.lexists(data):
                if machine.generation != 1:
                    raise RuntimeError("Missing user volume; restore it before restarting")
                # Format only our new, unpublished empty file. Never mount a guest disk on host.
                new = Path(stage) / "data.raw"
                with new.open("xb") as stream:
                    stream.truncate(data_gib * _GIB)
                new.chmod(0o600)
                self._run("mkfs.ext4", "-q", "-F", "-L", "TASI_DATA", str(new))
                os.link(new, data)
                new.unlink()
            if self.volume_gib(machine) != data_gib:
                raise RuntimeError("Unexpected user volume")
            overlay = Path(stage) / "boot.qcow2"
            self._run("qemu-img", "create", "-q", "-f", "qcow2", "-F", "raw",
                      "-b", str(self.template), str(overlay))
            overlay.chmod(0o600)
            os.replace(overlay, system)

    def _xml(self, machine):
        root = ET.Element("domain", type="kvm")
        ET.SubElement(root, "name").text = _PREFIX + machine.vm_id
        ET.SubElement(root, "uuid").text = machine.vm_id
        ET.SubElement(ET.SubElement(root, "metadata"), _TAG,
                      generation=str(machine.generation), owner=machine.owner_hash,
                      template=self.template_sha256)
        ET.SubElement(root, "memory", unit="MiB").text = str(machine.memory_mib or self.resources["memory_mib"])
        vcpus = str(machine.vcpus or self.resources["vcpus"])
        ET.SubElement(root, "vcpu", placement="static").text = vcpus
        os_node = ET.SubElement(root, "os")
        ET.SubElement(os_node, "type", arch="x86_64", machine="q35").text = "hvm"
        ET.SubElement(os_node, "boot", dev="hd")
        features = ET.SubElement(root, "features")
        ET.SubElement(features, "acpi")
        ET.SubElement(features, "apic")
        cpu = ET.SubElement(root, "cpu", mode="custom", match="exact", check="full")
        ET.SubElement(cpu, "model", fallback="forbid", vendor_id=_CPU_VENDOR).text = _CPU_MODEL
        ET.SubElement(cpu, "topology", sockets="1", cores=vcpus, threads="1")
        for event in ("on_poweroff", "on_reboot", "on_crash"):
            ET.SubElement(root, event).text = "destroy"
        devices = ET.SubElement(root, "devices")
        for path, target, fmt in zip(self._paths(machine), ("vda", "vdb"), ("qcow2", "raw")):
            disk = ET.SubElement(devices, "disk", type="file", device="disk")
            ET.SubElement(disk, "driver", name="qemu", type=fmt)
            ET.SubElement(disk, "source", file=str(path))
            ET.SubElement(disk, "target", dev=target, bus="virtio")
        ET.SubElement(devices, "controller", type="usb", model="none")
        ET.SubElement(devices, "memballoon", model="none")
        ET.SubElement(ET.SubElement(devices, "vsock", model="virtio"),
                      "cid", auto="no", address=str(machine.cid))
        ET.SubElement(ET.SubElement(devices, "rng", model="virtio"),
                      "backend", model="random").text = "/dev/urandom"
        return ET.tostring(root, encoding="unicode")

    def start(self, machine):
        if machine.image is not None:
            raise ValueError("KVM nodes do not accept Docker image overrides")
        with self._connection() as conn:
            if self._lookup(conn, machine)[0] is not None:
                raise RuntimeError("VM already exists")
            self._prepare_disks(machine)
            conn.createXML(self._xml(machine), 0)

    def running(self, machine):
        with self._connection() as conn:
            domain, xml = self._lookup(conn, machine)
            if domain is None:
                return False
            devices = xml.find("devices")
            volumes = [(disk.find("target").get("dev"), disk.find("source").get("file"),
                        disk.find("driver").get("type")) for disk in xml.findall("devices/disk")]
            memory = xml.find("memory")
            vcpus = machine.vcpus or self.resources["vcpus"]
            memory_mib = machine.memory_mib or self.resources["memory_mib"]
            expected_memory = {"KiB": memory_mib * 1024, "MiB": memory_mib}
            if (not domain.isActive() or xml.get("type") != "kvm" or devices is None
                    or xml.find("metadata/" + _TAG).get("template") != self.template_sha256
                    or xml.findtext("vcpu") != str(vcpus) or not _matches_cpu(xml, vcpus)
                    or memory is None or int(memory.text) != expected_memory.get(memory.get("unit", "KiB"))
                    or sorted(volumes) != [("vda", str(self._paths(machine)[0]), "qcow2"),
                                           ("vdb", str(self._paths(machine)[1]), "raw")]
                    or any(devices.find(tag) is not None for tag in
                           ("interface", "filesystem", "hostdev", "channel", "graphics", "redirdev"))):
                raise RuntimeError("Unexpected live domain configuration")
            return True

    def stop(self, machine):
        with self._connection() as conn:
            domain, _ = self._lookup(conn, machine)
            if domain is not None:
                try:
                    domain.shutdown()
                except Exception:
                    # ACPI may be unavailable. Stop only a freshly identified domain below.
                    pass
                else:
                    end = time.monotonic() + 8
                    while time.monotonic() < end and self._lookup(conn, machine)[0] is not None:
                        time.sleep(0.25)
                # A stalled guest cannot veto fencing. Recheck exact generation first.
                domain, _ = self._lookup(conn, machine)
                if domain is not None:
                    domain.destroy()
            if self._lookup(conn, machine)[0] is not None:
                raise RuntimeError("VM shutdown was not confirmed")
            self._paths(machine)[0].unlink(missing_ok=True)
