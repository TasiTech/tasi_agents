"""Minimal Linux checks shared by the trusted controller and the Kata entrypoint."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import uuid


ARM64_CPU_IDENTITY = hashlib.sha256(b"linux/arm64").hexdigest()


def arm64_kvm():
    return os.uname().machine in ("aarch64", "arm64")


def _boot_identity():
    boot = uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip())
    if not boot.int:
        raise RuntimeError("Unknown kernel identity")
    return hashlib.sha256(boot.hex.encode()).hexdigest()


def container_identity():
    namespace = os.readlink("/proc/self/ns/pid")
    if not re.fullmatch(r"pid:\[\d+\]", namespace):
        raise RuntimeError("Unknown PID namespace")
    return [_boot_identity(), hashlib.sha256(namespace.encode()).hexdigest()]


def kernel_identity():
    # Only opaque values reach the controller. The guest supplies its own boot identity.
    boot_id = _boot_identity()
    if arm64_kvm():
        # ARM KVM uses the physical CPU type. The guest still checks CPU count,
        # memory and swap before emitting this architecture marker.
        return [boot_id, ARM64_CPU_IDENTITY]
    cpu = Path("/proc/cpuinfo").read_text()
    models = re.findall(r"^model name\s*:\s*(.+)$", cpu, re.MULTILINE)
    if not models or len(set(models)) != 1:
        raise RuntimeError("Unknown processor identity")
    return [boot_id, hashlib.sha256(models[0].strip().encode()).hexdigest()]


def allocation():
    result = {
        "vcpus": int(os.environ["TASI_VCPUS"]),
        "memory_mib": int(os.environ["TASI_MEMORY_MIB"]),
        "data_gib": int(os.environ["TASI_WORKSPACE_GIB"]),
    }
    if min(result.values()) <= 0:
        raise RuntimeError("Invalid guest limits")
    return result


def verify_guest():
    limits = allocation()
    cpu = Path("/proc/cpuinfo").read_text()
    memory = Path("/proc/meminfo").read_text()
    kib = {name: int(n) for name, n in re.findall(r"^(MemTotal|SwapTotal):\s+(\d+) kB$", memory, re.M)}
    # A VM may reserve some RAM for the guest kernel. Refuse extra resources,
    # including any Kata default VM overhead still visible to user programs.
    if (os.cpu_count() != limits["vcpus"]
            or len(re.findall(r"^processor\s*:", cpu, re.M)) != limits["vcpus"]
            or not 0 < kib["MemTotal"] <= limits["memory_mib"] * 1024
            or kib["SwapTotal"] != 0):
        raise RuntimeError("Guest does not match the requested CPU and memory visibility")
    return kernel_identity()
