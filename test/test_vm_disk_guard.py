"""Compile filters in the test process. Install them only in disposable children."""

import ctypes
import errno
import os
from pathlib import Path
import subprocess
import sys
import unittest

from src.agent.vm import disk_guard


def _evaluate(code, arch, nr):
    # Evaluate only the three classic BPF opcodes emitted by the disk guard.
    pc = 0
    while True:
        ins = code[pc]
        pc += 1
        if ins.code == 0x20:
            value = {0: nr, 4: arch}[ins.k]
        elif ins.code == 0x15:
            pc += ins.jt if value == ins.k else ins.jf
        else:
            assert ins.code == 0x06
            return ins.k


class DiskGuardTest(unittest.TestCase):
    def test_filter_dispatch(self):
        for machine, arch, blocked in (
            ("x86_64", 0xC000003E, {137, 138, 0x40000089, 0x4000008A}),
            ("x86_64", 0x40000003, {99, 100, 268, 269}),
            ("aarch64", 0xC00000B7, {43, 44}),
            ("aarch64", 0x40000028, {99, 100, 266, 267}),
        ):
            with self.subTest(machine=machine, arch=arch):
                code = disk_guard._filter(machine)
                for nr in (*range(600), 0x40000088, 0x40000089, 0x4000008A, 0x4000008B):
                    expected = (0x50000 | errno.EPERM) if nr in blocked else 0x7fff0000
                    self.assertEqual(_evaluate(code, arch, nr), expected, nr)
                self.assertEqual(_evaluate(code, 0, 0), 0x50000 | errno.EPERM)
        with self.assertRaises(RuntimeError):
            disk_guard._filter("unknown")

    @unittest.skipUnless(
        sys.platform == "linux" and os.uname().machine in ("x86_64", "aarch64")
        and ctypes.sizeof(ctypes.c_void_p) == 8 and sys.byteorder == "little",
        "Linux 64-bit worker required",
    )
    def test_kernel_denies_capacity_in_worker_and_children(self):
        script = """
import errno, os, runpy, sys
from unittest.mock import patch
install = runpy.run_path(sys.argv[1])["install"]
if os.geteuid() == 0:
    os.setgroups([])
    os.setgid(65534)
    os.setuid(65534)
os.chdir("/")
fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
os.statvfs("/")
os.fstatvfs(fd)
with patch("ctypes.CDLL") as libc:
    libc.return_value.prctl.side_effect = [0, -1]
    try:
        install()
    except OSError:
        pass
    else:
        raise AssertionError("worker ignored failed filter installation")
    libc.return_value.prctl.side_effect = [0, 0]
    try:
        install()
    except RuntimeError as exc:
        assert "inactive" in str(exc)
    else:
        raise AssertionError("worker accepted an inactive filter")
install()

def check():
    assert os.stat("/").st_ino == os.fstat(fd).st_ino
    for query, target in ((os.statvfs, "/"), (os.fstatvfs, fd)):
        try:
            query(target)
        except OSError as exc:
            assert exc.errno == errno.EPERM, exc
        else:
            raise AssertionError("filesystem statistics were readable")

check()
pid = os.fork()
if pid == 0:
    check()
    os._exit(0)
assert os.waitpid(pid, 0) == (pid, 0)
"""
        subprocess.run([sys.executable, "-I", "-B", "-c", script, str(Path(disk_guard.__file__).resolve())],
                       check=True, timeout=15)
