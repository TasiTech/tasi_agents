"""Offline template checks. No VM, Docker, systemd or real system directories."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.vm import prepare_guest as provision
from src.agent.vm.node import NodeLimits


IMAGE = "sha256:" + "a" * 64


@pytest.fixture
def builder(tmp_path, monkeypatch):
    for name in ("sys/class/block/vda", "var/lib", "etc/systemd/system", "opt"):
        (tmp_path / name).mkdir(parents=True)
    (tmp_path / "etc/fstab").write_bytes(b"/dev/vda1 / ext4 defaults 0 1")
    monkeypatch.setattr(provision, "_run", lambda *args, **kw: "")
    return tmp_path


def test_offline_bundle_contains_only_guest_material_and_verify_is_read_only(tmp_path):
    media = tmp_path / "media"
    provision.bundle(media)
    assert {f.name for f in media.iterdir()} == {"prepare_guest.py", "guest.py", "skill_mount.py", provision.SERVICE}
    assert (media / "guest.py").read_text(encoding="utf8") == (
        provision.HERE.parents[1] / "src/agent/vm/guest.py").read_text(encoding="utf8")
    with pytest.raises(FileExistsError):
        provision.bundle(media)
    archive = tmp_path / "image.tar"
    archive.write_bytes(b"offline test")
    args = [sys.executable, "-I", str(media / "prepare_guest.py"), "verify", "--archive", str(archive), "--sha256"]
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert subprocess.run([*args, digest], capture_output=True).returncode == 0
    assert subprocess.run([*args, "0" * 64], capture_output=True).returncode == 1
    args[3] = "install"
    assert subprocess.run([*args, digest], capture_output=True).returncode == 2  # Missing builder confirmation


def test_digest_rejected_before_any_install_step(tmp_path, monkeypatch):
    provision.bundle(tmp_path / "media")
    monkeypatch.setattr(provision, "HERE", tmp_path / "media")
    monkeypatch.setattr(provision, "_builder", lambda *_: pytest.fail("No host check expected"))
    monkeypatch.setattr(provision, "_run", lambda *_: pytest.fail("Unexpected command"))
    with (provision.HERE / "guest.py").open("rb") as stream:
        with pytest.raises(ValueError, match="SHA-256"):
            provision.install(stream, "a" * 64, 2, 1800)


@pytest.mark.parametrize("existing", [
    "sys/class/block/vdb", "dev/disk/by-label/TASI_DATA", "var/lib/tasi-guest",
    "opt/tasi-vm", "etc/tasi-node", "etc/tasi-vm-guest.conf",
])
def test_user_disk_or_existing_service_blocks_install(builder, existing, monkeypatch):
    (builder / existing).mkdir(parents=True)
    monkeypatch.setattr(provision, "_run", lambda *args: pytest.fail("Must not contact Docker"))
    with pytest.raises(RuntimeError):
        provision._clean(builder)
    assert (builder / "etc/fstab").read_bytes() == b"/dev/vda1 / ext4 defaults 0 1"


def test_builder_must_have_empty_docker_and_no_other_mounts(builder, monkeypatch):
    monkeypatch.setattr(provision, "_run", lambda *args: "existing" if "volume" in args else "")
    with pytest.raises(RuntimeError, match="Docker"):
        provision._clean(builder)
    (builder / "etc/fstab").write_text("LABEL=TASI_DATA /mnt/data ext4 defaults 0 2")
    with pytest.raises(RuntimeError, match="数据卷"):
        provision._clean(builder)


def test_fixed_image_id_and_fstab_for_fresh_template(builder, monkeypatch):
    provision._clean(builder)
    archive = builder / "image.tar"
    archive.write_bytes(b"test runtime")
    metadata = {"Id": IMAGE, "Os": "linux", "Architecture": "amd64", "Config": {}}
    outputs = [IMAGE, IMAGE]

    def docker(*args, stdin=None):
        assert args[:3] == provision.DOCKER
        if "load" in args:
            assert stdin.read() == archive.read_bytes()
            return ""
        if "ls" in args:
            return "\n".join(outputs)
        assert "inspect" in args and args[-1] == IMAGE
        return json.dumps(metadata)

    monkeypatch.setattr(provision, "_run", docker)
    with archive.open("rb") as stream:
        provision.verify(stream, hashlib.sha256(archive.read_bytes()).hexdigest())
        pinned = provision._import_image(stream)
    assert pinned == IMAGE
    unit = (provision.HERE / provision.SERVICE).read_text(encoding="utf8")
    provision._configure(builder, pinned, 2, 1800, "# fake guest", unit, "# skills")
    assert (builder / "opt/tasi-vm/skill_mount.py").read_text() == "# skills"
    assert (builder / "etc/fstab").read_text().splitlines() == [
        "/dev/vda1 / ext4 defaults 0 1", "/dev/vdb /var/lib/tasi-guest ext4 defaults,nodev,nosuid 0 2"]
    assert (builder / "etc/tasi-vm-guest.conf").read_text().splitlines() == [
        "TASI_VM_GUEST_IMAGE=" + IMAGE, "TASI_VM_GUEST_SESSIONS=2", "TASI_VM_GUEST_TIMEOUT=1800"]
    assert "ConditionPathIsMountPoint=/var/lib/tasi-guest" in unit
    assert "/dev/vdb" in unit and "EnvironmentFile=/etc/tasi-vm-guest.conf" in unit
    for invalid in ("volumes", "multiple"):
        if invalid == "volumes":
            metadata["Config"]["Volumes"] = {"/data": {}}
        else:
            metadata["Config"].clear()
            outputs.append("sha256:" + "b" * 64)
        with archive.open("rb") as stream, pytest.raises(RuntimeError):
            provision._import_image(stream)


def test_node_example_matches_service_and_scheduler():
    service = (provision.HERE / "tasi-vm-node.service").read_text(encoding="utf8")
    config = json.loads((provision.HERE / "node.example.json").read_text())
    assert config["limits"] == vars(NodeLimits())
    assert config["hypervisor"]["template_sha256"] == "0" * 64
    assert "PYTHONPATH=/opt/tasi-node/src/agent" in service
    assert "ExecStart=/usr/bin/python3 -m vm.server /etc/tasi-node/node.json" in service
    assert f'ReadWritePaths={config["hypervisor"]["disk_dir"]}' in service
    assert all(f"TASI_VM_{name}=" in service for name in ("CA", "KEY", "CERT"))
    assert Path(config["state_dir"]).name == "state"


@pytest.mark.parametrize("backend", ["native", "both"])
def test_native_template_uses_immutable_worker_root_and_optional_docker(builder, monkeypatch, backend):
    raw = b"hsqs" + b"test contents"
    image = builder / "guest.squashfs"
    image.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    calls = []

    def command(*args, **kwargs):
        calls.append(args)
        return "--disable-userns --unshare-cgroup --size" if "--help" in args else ""

    monkeypatch.setattr(provision, "_run", command)
    provision._clean(builder, docker=backend == "both")
    unit = (provision.HERE / provision.SERVICE).read_text(encoding="utf8")
    with image.open("rb") as stream:
        provision.verify(stream, digest)
        provision._check_native(stream)
        provision._configure(builder, IMAGE if backend == "both" else "", 2, 1800,
                             "# mock", unit, "# skills", stream, digest)
    config = (builder / "etc/tasi-vm-guest.conf").read_text()
    service = (builder / "etc/systemd/system" / provision.SERVICE).read_text()
    assert f"TASI_VM_GUEST_BACKEND={backend}" in config
    assert (builder / "opt/tasi-vm/rootfs.squashfs").read_bytes() == raw
    assert provision.ROOTFS_FSTAB in (builder / "etc/fstab").read_text().splitlines()
    assert "ConditionPathIsMountPoint=/opt/tasi-vm/rootfs" in service
    assert "RequiresMountsFor=/opt/tasi-vm/rootfs" in service
    assert ("docker.service" in service) == (backend == "both")
    assert (IMAGE in config) == (backend == "both")
    assert any(args[0] == "/usr/bin/docker" for args in calls) == (backend == "both")


def test_native_install_does_not_call_docker(builder, monkeypatch):
    media = builder / "media"
    provision.bundle(media)
    monkeypatch.setattr(provision, "HERE", media)
    monkeypatch.setattr(provision, "_builder", lambda *_: None)
    monkeypatch.setattr(provision, "_clean", lambda root, docker: None if not docker else pytest.fail())
    monkeypatch.setattr(provision, "_import_image", lambda *_: pytest.fail("Unexpected Docker import"))
    monkeypatch.setattr(provision, "_configure", lambda root, image, *rest: None if image == "" else pytest.fail())
    monkeypatch.setattr(provision, "_run", lambda *a: "--disable-userns --unshare-cgroup --size")
    archive = builder / "worker.squashfs"
    archive.write_bytes(b"hsqs-test")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    with archive.open("rb") as stream:
        assert provision.install(stream, digest, 2, 1800, backend="native") == "squashfs:" + digest
    with archive.open("rb") as stream, pytest.raises(ValueError):
        provision.install(stream, digest, 2, 1800, backend="both")
    monkeypatch.setattr(provision, "_run", lambda *a: "")
    with archive.open("rb") as stream, pytest.raises(RuntimeError, match="bubblewrap"):
        provision._check_native(stream)
    archive.write_bytes(b"unusable")
    with archive.open("rb") as stream, pytest.raises(RuntimeError, match="SquashFS"):
        provision._check_native(stream)
