"""Offline unit tests; all fixtures are locally generated data-only wheels."""

import asyncio
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from src.agent.vm import packages


def test_native_wheels_must_belong_to_readonly_worker_root(monkeypatch):
    class Root:
        @staticmethod
        def stat():
            return SimpleNamespace(st_uid=65534, st_dev=4)

    mount = SimpleNamespace(f_flag=1)
    entry = SimpleNamespace(st_uid=65534, st_dev=4)
    monkeypatch.setattr(packages, "Path", lambda path: Root())
    monkeypatch.setattr(packages, "os", SimpleNamespace(
        environ={}, statvfs=lambda path: mount, ST_RDONLY=1, geteuid=lambda: 100001))
    assert not packages._trusted_owner("wheel", entry)
    packages.os.environ["TASI_VM_NATIVE_ROOT"] = "1"
    assert packages._trusted_owner("wheel", entry)
    mount.f_flag = 0
    assert not packages._trusted_owner("wheel", entry)
    mount.f_flag = 1
    entry.st_dev = 5
    assert not packages._trusted_owner("wheel", entry)
    entry.st_dev, entry.st_uid = 4, 100001
    assert not packages._trusted_owner("wheel", entry)


def pin(folder, dist, version="1.0"):
    base = f"{dist}-{version}"
    metadata = f"{base}.dist-info"
    wheel = folder / f"{base}-py3-none-any.whl"
    objects = {
        f"{dist}/example.txt": b"data only",
        f"{metadata}/METADATA": f"Metadata-Version: 2.1\nName: {dist}\nVersion: {version}\n\n".encode(),
        f"{metadata}/WHEEL": b"Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
    }
    with ZipFile(wheel, "w") as archive:
        records = []
        for name, data in objects.items():
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
            records.append(f"{name},sha256={digest},{len(data)}")
            archive.writestr(name, data)
        records.append(f"{metadata}/RECORD,,")
        archive.writestr(f"{metadata}/RECORD", "\n".join(records) + "\n")
    return {"file": wheel.name, "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest()}


@pytest.fixture
def catalog(monkeypatch, tmp_path):
    root, wheels = tmp_path / "session", tmp_path / "wheels"
    root.mkdir()
    wheels.mkdir(mode=0o755)
    monkeypatch.setattr(packages, "_WHEELS", wheels)
    if os.name == "posix":
        monkeypatch.setattr(packages, "_ADMIN_UID", os.geteuid())
    tool = packages.InstallPackageTool(root)
    approved = {"demo-data": {"1.0": [pin(wheels, "demo_data"), pin(wheels, "sample")]}}

    def save(entries=approved):
        (wheels / "manifest.json").write_text(json.dumps({"packages": entries}), encoding="utf-8")

    save()
    return tool, save, approved


def run(tool, *args, **kwargs):
    return asyncio.run(tool.execute(*args, **kwargs))


def test_worker_image_verifies_exact_wheel_set(catalog):
    tool, save, approved = catalog
    packages.verify_wheel_directory()
    assert run(tool, user_id="alice", session_id="test").success
    save({})
    with pytest.raises(ValueError, match="exactly"):
        packages.verify_wheel_directory()
    approved["demo-data"]["1.0"][0]["sha256"] = "0" * 64
    save(approved)
    with pytest.raises(ValueError, match="checksum"):
        packages.verify_wheel_directory()


def test_data_only_wheel_install_offline(catalog, monkeypatch):
    pytest.importorskip("pip")
    tool, _, _ = catalog
    original_path = sys.path.copy()
    monkeypatch.setenv("PYTHONPATH", "/opt/tasi")
    packages.configure_child_python(tool.root)
    assert sys.path == original_path
    assert os.environ["PYTHONPATH"].split(os.pathsep)[0] == str(tool.root / ".deps")
    assert tool.name == "install_package"
    assert json.loads(run(tool).content) == {"demo-data": ["1.0"]}
    result = run(tool, package="Demo_Data")
    assert result.success, result
    for name in ("demo_data", "sample"):
        assert (tool.root / ".deps" / name / "example.txt").read_bytes() == b"data only"
    assert [p.name for p in tool.root.iterdir()] == [".deps"]


def test_isolated_pip_flags_and_update_preserves_selection(catalog, monkeypatch):
    tool, save, approved = catalog
    calls = []
    monkeypatch.setenv("PIP_INDEX_URL", "unused")
    monkeypatch.setenv("PYTHONPATH", "untrusted")

    def command(argv, **kwargs):
        assert argv[:5] == [sys.executable, "-I", "-B", "-m", "pip"]
        assert set(argv) >= {"--no-index", "--require-hashes", "--only-binary=:all:", "--no-deps", "--isolated"}
        env = kwargs["env"]
        assert "PYTHONPATH" not in env and "PIP_INDEX_URL" not in env
        assert env["PIP_CONFIG_FILE"] == os.devnull and kwargs["check"] and kwargs["timeout"] <= 120
        requirements = Path(argv[argv.index("--requirement") + 1]).read_text().splitlines()
        assert all(s.startswith("file:///") and " --hash=sha256:" in s for s in requirements)
        calls.append(requirements)
        Path(argv[argv.index("--target") + 1]).mkdir()

    monkeypatch.setattr(packages.subprocess, "run", command)
    assert run(tool, "demo-data").success
    approved["other"] = {"2.0": [pin(packages._WHEELS, "other", "2.0")]}
    save()
    assert run(tool, "other").success
    assert [len(pins) for pins in calls] == [2, 3]
    marker = tool.root / ".deps" / ".tasi-installed.json"
    assert json.loads(marker.read_text()) == {"demo-data": "1.0", "other": "2.0"}


def test_invalid_options_and_missing_manifest_do_not_start_pip(catalog, monkeypatch):
    tool, save, approved = catalog
    monkeypatch.setattr(packages.subprocess, "run", lambda *a, **k: pytest.fail("pip unexpectedly invoked"))
    for name in ("", "../demo-data", "demo-data==1.0", "demo-data[extra]", "--upgrade", "unknown"):
        assert not run(tool, name).success
    assert not run(tool, package="demo-data", index="anything").success
    assert not run(tool, version="1.0").success
    assert not run(tool, "demo-data", "latest").success
    approved["demo-data"]["2.0"] = [pin(packages._WHEELS, "demo_data", "2.0")]
    save()
    assert not run(tool, "demo-data").success
    save({})
    assert "没有可用" in run(tool).content
    assert not run(tool, "demo-data").success
    (packages._WHEELS / "manifest.json").unlink()
    assert "没有可用" in run(tool).content


@pytest.mark.parametrize("change", ["source", "digest", "missing", "traversal", "conflict", "primary"])
def test_bad_dependency_closure_fails_before_pip(catalog, monkeypatch, change):
    tool, save, approved = catalog
    monkeypatch.setattr(packages.subprocess, "run", lambda *a, **k: pytest.fail("invalid pin reached pip"))
    entries = approved["demo-data"]["1.0"]
    if change == "source":
        entries[1]["file"] = "source.tar.gz"
    elif change == "digest":
        entries[1]["sha256"] = "0" * 64
    elif change == "missing":
        del entries[1]["sha256"]
    elif change == "traversal":
        entries[1]["file"] = "../" + entries[1]["file"]
    elif change == "conflict":
        entries.append(pin(packages._WHEELS, "sample", "2.0"))
    else:
        entries.pop(0)
    save()
    assert not run(tool, "demo-data").success
    assert not list(tool.root.iterdir())


def test_pip_failure_preserves_previous_site(catalog, monkeypatch):
    tool, _, _ = catalog
    site = tool.root / ".deps"
    site.mkdir()
    (site / ".tasi-installed.json").write_text("{}")
    (site / "old.txt").write_bytes(b"keep")

    def fail(*args, **kwargs):
        raise subprocess.CalledProcessError(1, ["pip"])

    monkeypatch.setattr(packages.subprocess, "run", fail)
    assert not run(tool, "demo-data").success
    assert (site / "old.txt").read_bytes() == b"keep"
    assert list(tool.root.iterdir()) == [site]
