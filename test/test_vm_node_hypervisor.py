"""Verify libvirt contracts with inert fake XML and tiny throwaway files only."""

from contextlib import nullcontext
from dataclasses import replace
import hashlib
import os
from pathlib import Path
import shutil
import sqlite3
import uuid
import xml.etree.ElementTree as ET

import pytest

from src.agent.vm.hypervisor import LibvirtBackend, Machine
from src.agent.vm.node import NodeError, VMNode


class FakeDomain:
    def __init__(self, host, xml):
        self.host, self.tree = host, ET.fromstring(xml)

    def XMLDesc(self, flags):
        return ET.tostring(self.tree)

    def UUIDString(self):
        return self.tree.findtext("uuid")

    def name(self):
        return self.tree.findtext("name")

    def isActive(self):
        return self in self.host.domains

    def isPersistent(self):
        return False

    def shutdown(self):
        self.host.domains.remove(self)


class FakeLibvirt:
    def __init__(self):
        self.domains = []

    def listAllDomains(self):
        return list(self.domains)

    def createXML(self, xml, flags):
        assert not flags
        self.domains.append(FakeDomain(self, xml))


@pytest.fixture
def kvm(tmp_path, monkeypatch):
    monkeypatch.setattr("src.agent.vm.hypervisor._GIB", 1024)
    template = tmp_path / "trusted.raw"
    template.write_bytes(b"trusted")
    template.chmod(0o600)
    digest = hashlib.sha256(template.read_bytes()).hexdigest()
    manager = LibvirtBackend(template, digest, tmp_path)
    manager.formats = []
    manager.host = FakeLibvirt()

    def format_disk(*args):
        if args[0] == "mkfs.ext4":
            disk = Path(args[-1])
            assert disk.stat().st_size <= 64 * 1024
            assert disk.read_bytes() == bytes(disk.stat().st_size)
            manager.formats.append(args[-1])
        else:
            assert args[:-1] == ("qemu-img", "create", "-q", "-f", "qcow2", "-F", "raw", "-b", str(template))
            Path(args[-1]).write_bytes(b"stub")

    monkeypatch.setattr(manager, "_run", format_disk)
    monkeypatch.setattr(manager, "_connection", lambda: nullcontext(manager.host))
    if os.name == "nt":
        monkeypatch.setattr(os, "link", shutil.copyfile)
    manager.machine = Machine(str(uuid.uuid4()), 1, 7, "a" * 64)
    return manager


def test_kvm_definition_and_storage_lifecycle(kvm):
    machine = kvm.machine
    kvm.start(machine)
    assert kvm.running(machine)
    xml = kvm.host.domains[0].tree
    assert xml.attrib == {"type": "kvm"}
    assert xml.findtext("vcpu") == "2"
    assert xml.find("cpu").attrib == {"mode": "custom", "match": "exact", "check": "full"}
    assert xml.findtext("cpu/model") == "Nehalem-IBRS"
    assert xml.find("cpu/model").attrib == {"fallback": "forbid", "vendor_id": "GenuineIntel"}
    assert xml.find("cpu/topology").attrib == {"sockets": "1", "cores": "2", "threads": "1"}
    assert xml.findtext("memory") == "4096"
    assert xml.find("devices/vsock/cid").attrib == {"auto": "no", "address": "7"}
    assert not any(xml.find("devices/" + tag) is not None
                   for tag in ("interface", "hostdev", "filesystem", "graphics", "channel"))
    kvm.verify_inventory([machine])
    system, data = kvm._paths(machine)
    with data.open("r+b") as f:
        f.write(b"session-state")
    kvm.stop(machine)
    assert not system.exists() and data.exists() and not kvm.running(machine)
    second = replace(machine, generation=2, cid=8)
    kvm.start(second)
    assert data.read_bytes().startswith(b"session-state") and len(kvm.formats) == 1
    assert kvm.running(second)
    with pytest.raises(RuntimeError, match="identity"):
        kvm.stop(machine)
    assert kvm.running(second)


@pytest.mark.parametrize("path,attributes", [
    ("cpu", {"mode": "host-passthrough"}),
    ("cpu", {"mode": "host-model"}),
    ("cpu", {"mode": "maximum"}),
    ("cpu", {"check": "partial"}),
    ("cpu", {"match": "minimum"}),
    ("cpu/model", {"fallback": "allow"}),
    ("cpu/model", {"vendor_id": "AuthenticAMD"}),
    ("cpu/topology", {"cores": "56"}),
    ("cpu/topology", {"sockets": "2", "cores": "1"}),
    ("cpu/topology", {"dies": "2"}),
    ("cpu/cache", {"mode": "passthrough"}),
    ("cpu/maxphysaddr", {"mode": "passthrough"}),
])
def test_running_refuses_host_cpu_or_changed_policy(kvm, path, attributes):
    kvm.start(kvm.machine)
    xml = kvm.host.domains[0].tree
    element = xml.find(path)
    if element is None:
        element = ET.SubElement(xml.find("cpu"), path.split("/")[1])
    element.attrib.update(attributes)
    with pytest.raises(RuntimeError, match="configuration"):
        kvm.running(kvm.machine)
    # The node must still be able to shut down its own out-of-policy guest.
    kvm.stop(kvm.machine)
    assert not kvm.host.domains


def test_node_refuses_changed_model_when_reusing_guest(kvm, tmp_path):
    node = VMNode(tmp_path, kvm)
    try:
        lease = node.acquire("alice", "a", "first")
        assert node.release(lease)
        cpu = kvm.host.domains[0].tree.find("cpu")
        # Libvirt can expand default topology values and features in live XML.
        cpu.find("topology").attrib.update(dies="1", clusters="1")
        ET.SubElement(cpu, "feature", policy="require", name="hypervisor")
        assert node.release(node.acquire("alice", "b", "second"))
        cpu.find("model").text = "qemu64"
        with pytest.raises(NodeError, match="unavailable"):
            node.acquire("alice", "c", "third")
        assert not kvm.host.domains
    finally:
        node.close()


def test_kvm_unknown_domain_or_identity_is_not_adopted(kvm):
    m = kvm.machine
    kvm.start(m)
    with pytest.raises(RuntimeError, match="Untracked"):
        kvm.verify_inventory([])
    for wrong in (replace(m, owner_hash="b" * 64), replace(m, cid=9)):
        with pytest.raises(RuntimeError, match="identity"):
            kvm.stop(wrong)
    with pytest.raises(RuntimeError, match="exists"):
        kvm.start(m)
    assert kvm.running(m)
    ET.SubElement(kvm.host.domains[0].tree.find("devices"), "interface")
    with pytest.raises(RuntimeError, match="configuration"):
        kvm.running(m)


def test_never_recreate_missing_user_volume_or_accept_template_drift(kvm):
    with pytest.raises(RuntimeError, match="Missing user volume"):
        kvm.start(replace(kvm.machine, generation=2))
    kvm.template.write_bytes(b"wrong template")
    with pytest.raises(ValueError, match="digest"):
        kvm.start(kvm.machine)
    assert not kvm.host.domains and not kvm.formats


def test_vm_does_not_accept_custom_docker_image(kvm):
    with pytest.raises(ValueError, match="image"):
        kvm.start(replace(kvm.machine, image="sha256:" + "a" * 64))
    with pytest.raises(ValueError, match="immutable"):
        replace(kvm.machine, image="worker:latest")
    assert not kvm.host.domains and not kvm.formats


def test_node_sizing_controls_xml_and_actual_volume(kvm, tmp_path):
    size = {"vcpus": 6, "memory_mib": 8192, "data_gib": 12}
    node = VMNode(tmp_path, kvm, resource_caps=size)
    try:
        first = node.acquire("alice", "a", "1", resources=size)
        xml = kvm.host.domains[0].tree
        assert xml.findtext("vcpu") == "6" and xml.findtext("memory") == "8192"
        assert xml.find("cpu/topology").get("cores") == "6"
        data = tmp_path / (first.vm_id + ".data.raw")
        assert data.stat().st_size == 12 * 1024
        with data.open("r+b") as stream:
            stream.write(b"user files")
        assert node.release(first)
        second = node.acquire("alice", "b", "2")
        assert first.vm_id == second.vm_id and second.generation == 2
        assert kvm.host.domains[0].tree.findtext("vcpu") == "2"
        assert data.read_bytes().startswith(b"user files") and len(kvm.formats) == 1
        assert node.instances()[0]["resources"] == {**kvm.resources, "data_gib": 12}
        assert node.release(second) and node.stop("alice")
        # Even a valid integral GiB size cannot replace the recorded allocation.
        with data.open("r+b") as stream:
            stream.truncate(10 * 1024)
        with pytest.raises(NodeError, match="unavailable"):
            node.acquire("alice", "c", "3")
        assert not kvm.host.domains and len(kvm.formats) == 1
    finally:
        node.close()


def test_upgrade_old_ledger_reads_existing_size_and_rejects_missing_or_invalid_volume(kvm, tmp_path):
    ids = {name: str(uuid.uuid4()) for name in ("good", "missing", "invalid")}
    with sqlite3.connect(tmp_path / "node.sqlite3") as db:
        db.executescript("""
            CREATE TABLE vms (user_id TEXT PRIMARY KEY, vm_id TEXT UNIQUE NOT NULL,
                status TEXT NOT NULL, generation INTEGER NOT NULL DEFAULT 0,
                cid INTEGER UNIQUE, last_used REAL NOT NULL);
            CREATE TABLE jobs (seq INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL UNIQUE,
                user_id TEXT NOT NULL REFERENCES vms(user_id), session_id TEXT NOT NULL,
                status TEXT NOT NULL, deadline REAL NOT NULL, heartbeat REAL, generation INTEGER);
        """)
        db.executemany("INSERT INTO vms VALUES (?,?,'stopped',1,?,0)",
                       [(name, vm_id, cid) for cid, (name, vm_id) in enumerate(ids.items(), start=3)])
    db.close()
    saved = tmp_path / (ids["good"] + ".data.raw")
    saved.write_bytes(b"1" * (16 * 1024))
    (tmp_path / (ids["invalid"] + ".data.raw")).write_bytes(b"damaged")
    node = VMNode(tmp_path, kvm)
    try:
        for name in ("missing", "invalid"):
            with pytest.raises(NodeError, match="unavailable"):
                node.acquire(name, "s", name)
        good = node.acquire("good", "s", "good")
        assert good.vm_id == ids["good"] and good.generation == 2
        assert node.instances()[0]["resources"]["data_gib"] == 16
        assert saved.read_bytes() == b"1" * (16 * 1024) and not kvm.formats
    finally:
        node.close()
