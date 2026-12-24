"""Build a Linux seccomp BPF program using the system libseccomp library."""
from __future__ import annotations

import ctypes
import ctypes.util
import errno
import os
import platform
import tempfile
from contextlib import contextmanager


class ArgComparison(ctypes.Structure):
    _fields_ = [("arg", ctypes.c_uint), ("op", ctypes.c_uint), ("datum_a", ctypes.c_uint64), ("datum_b", ctypes.c_uint64)]


def available_library() -> str | None:
    return ctypes.util.find_library("seccomp")


@contextmanager
def process_filter():
    if platform.system() != "Linux":
        yield None
        return
    library = available_library()
    if not library:
        raise RuntimeError("Native Linux sandbox requires libseccomp (Debian/Ubuntu: install libseccomp2)")
    api = ctypes.CDLL(library, use_errno=True)
    api.seccomp_init.argtypes = [ctypes.c_uint32]
    api.seccomp_init.restype = ctypes.c_void_p
    api.seccomp_release.argtypes = [ctypes.c_void_p]
    api.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    api.seccomp_syscall_resolve_name.restype = ctypes.c_int
    api.seccomp_rule_add_array.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint, ctypes.POINTER(ArgComparison)]
    api.seccomp_export_bpf.argtypes = [ctypes.c_void_p, ctypes.c_int]
    context = api.seccomp_init(0x7FFF0000)  # SCMP_ACT_ALLOW
    if not context:
        raise RuntimeError("Cannot initialize the Linux syscall filter")
    try:
        def add(name: str, action: int, comparison: ArgComparison | None = None):
            number = api.seccomp_syscall_resolve_name(name.encode())
            if number < 0:
                raise RuntimeError(f"libseccomp cannot resolve {name}; update libseccomp or use Docker")
            rc = api.seccomp_rule_add_array(context, action, number, int(comparison is not None),
                                           ctypes.byref(comparison) if comparison is not None else None)
            if rc < 0:
                raise OSError(-rc, f"Cannot filter {name}: {os.strerror(-rc)}")
        deny = 0x00050000 | errno.EPERM  # SCMP_ACT_ERRNO
        add("socket", deny, ArgComparison(0, 4, 1, 0))  # arg0 == AF_UNIX
        for syscall in ("io_uring_setup", "io_uring_enter", "io_uring_register", "ptrace", "process_vm_readv", "process_vm_writev", "setns", "unshare"):
            add(syscall, deny)
        # clone3's pointer argument cannot be inspected by classic BPF. ENOSYS
        # makes libc fall back to clone, where CLONE_NEWUSER can be filtered.
        add("clone3", 0x00050000 | errno.ENOSYS)
        add("clone", deny, ArgComparison(0, 7, 0x10000000, 0x10000000))
        with tempfile.TemporaryFile() as stream:
            rc = api.seccomp_export_bpf(context, stream.fileno())
            if rc < 0:
                raise OSError(-rc, "Cannot export the Linux syscall filter")
            stream.seek(0)
            yield stream.fileno()
    finally:
        api.seccomp_release(context)
