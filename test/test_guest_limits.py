"""Synthetic Kata guest resource views. Never collect a real machine's statistics."""
import json
from unittest.mock import Mock

import pytest

from src.agent.vm import guest_limits


@pytest.fixture
def guest(monkeypatch):
    fs = {
        "/proc/cpuinfo": "processor : 0\nmodel name : virtual\nprocessor : 1\nmodel name : virtual\n",
        "/proc/meminfo": "MemTotal:  4123456 kB\nSwapTotal: 0 kB\n",
        "/proc/sys/kernel/random/boot_id": "00000000-1234-1234-5678-012345678900",
    }
    monkeypatch.setattr(guest_limits, "Path", lambda name: Mock(read_text=lambda: fs[name]))
    monkeypatch.setattr(guest_limits.os, "cpu_count", lambda: 2)
    for name, size in (("VCPUS", 2), ("MEMORY_MIB", 4096), ("WORKSPACE_GIB", 10)):
        monkeypatch.setenv("TASI_" + name, str(size))
    return fs


def test_only_configured_limits_and_opaque_identity(guest):
    assert guest_limits.allocation() == {"vcpus": 2, "memory_mib": 4096, "data_gib": 10}
    identity = guest_limits.verify_guest()
    assert len(identity) == 2 and all(len(part) == 64 for part in identity)
    assert "virtual" not in json.dumps(identity)


@pytest.mark.parametrize("file,value", [
    ("cpuinfo", "processor : 2\n"), ("meminfo", "MemTotal: 263981332 kB\n"), ("meminfo", "SwapTotal: 1024 kB\n"),
])
def test_extra_resources_refuse_boot(guest, file, value):
    guest["/proc/" + file] += value
    with pytest.raises(RuntimeError):
        guest_limits.verify_guest()
