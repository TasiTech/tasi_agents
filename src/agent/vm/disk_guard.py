"""Keep shared backing-store statistics out of Linux session workers."""

import ctypes as c
import errno
import os
import sys


# Linux UAPI audit.h and the x86, arm and asm-generic syscall tables.
# x32 shares AUDIT_ARCH_X86_64. The 32-bit ABIs also have statfs64/fstatfs64.
_X32 = 0x40000000
_CALLS = {
    "x86_64": {
        0xC000003E: (137, 138, _X32 | 137, _X32 | 138),
        0x40000003: (99, 100, 268, 269),
    },
    "aarch64": {
        0xC00000B7: (43, 44),
        0x40000028: (99, 100, 266, 267),
    },
}
_LD_W_ABS, _JEQ_K, _RET_K = 0x20, 0x15, 0x06
_JSET_K = 0x45
_DENY, _ALLOW = 0x00050000 | errno.EPERM, 0x7FFF0000
_FALLBACK = 0x00050000 | errno.ENOSYS
_CLONE_NAMESPACES = 0x7E020080  # CLONE_NEW{CGROUP,UTS,IPC,USER,PID,NET,NS,TIME}
_NAMESPACES = {  # clone, unshare, setns; clone3 is 435 across these ABIs
    0xC000003E: (56, 272, 308),
    0x40000003: (120, 310, 346),
    0xC00000B7: (220, 97, 268),
    0x40000028: (120, 337, 375),
}
_MOUNTS = {  # mount, umount (where present), umount2, pivot_root, chroot
    0xC000003E: (165, 166, 155, 161),
    0x40000003: (21, 22, 52, 217, 61),
    0xC00000B7: (40, 39, 41, 51),
    0x40000028: (21, 22, 52, 218, 61),
}
_NEW_MOUNTS = (428, 429, 430, 431, 432, 433, 442)
_PR_SET_NO_NEW_PRIVS, _PR_SET_SECCOMP, _SECCOMP_MODE_FILTER = 38, 22, 2


class _Instruction(c.Structure):
    _fields_ = [("code", c.c_ushort), ("jt", c.c_ubyte), ("jf", c.c_ubyte), ("k", c.c_uint32)]


class _Program(c.Structure):
    _fields_ = [("len", c.c_ushort), ("filter", c.POINTER(_Instruction))]


class _CapabilityHeader(c.Structure):
    _fields_ = [("version", c.c_uint32), ("pid", c.c_int)]


class _CapabilityData(c.Structure):
    _fields_ = [("effective", c.c_uint32), ("permitted", c.c_uint32), ("inheritable", c.c_uint32)]


def _filter(machine, deny_namespace_changes=False, deny_mounts=False):
    if machine not in _CALLS:
        raise RuntimeError("Unsupported session worker architecture")
    code = [(_LD_W_ABS, 0, 0, 4)]  # seccomp_data.arch
    for arch, calls in _CALLS[machine].items():
        block = [(_LD_W_ABS, 0, 0, 0)]  # seccomp_data.nr
        for number in calls:
            block.extend([(_JEQ_K, 0, 1, number), (_RET_K, 0, 0, _DENY)])
        if deny_mounts:
            for mode in ((0, _X32) if arch == 0xC000003E else (0,)):
                for number in (*_MOUNTS[arch], *_NEW_MOUNTS):
                    block.extend([(_JEQ_K, 0, 1, number | mode), (_RET_K, 0, 0, _DENY)])
        if deny_namespace_changes:
            clone, unshare, setns = _NAMESPACES[arch]
            for mode in ((0, _X32) if arch == 0xC000003E else (0,)):
                for number in (unshare | mode, setns | mode):
                    block.extend([(_JEQ_K, 0, 1, number), (_RET_K, 0, 0, _DENY)])
                # Let libc fall back to clone for ordinary threads and children.
                block.extend([(_JEQ_K, 0, 1, 435 | mode), (_RET_K, 0, 0, _FALLBACK)])
                block.extend([(_JEQ_K, 0, 4, clone | mode), (_LD_W_ABS, 0, 0, 16),
                              (_JSET_K, 0, 1, _CLONE_NAMESPACES), (_RET_K, 0, 0, _DENY),
                              (_LD_W_ABS, 0, 0, 0)])
        block.append((_RET_K, 0, 0, _ALLOW))
        code.append((_JEQ_K, 0, len(block), arch))
        code.extend(block)
    code.append((_RET_K, 0, 0, _DENY))  # Unknown syscall ABI.
    return (_Instruction * len(code))(*code)


def install(*, deny_namespace_changes=False, runc_root=False, deny_mounts=False) -> None:
    """Stack a permanent filter after dropping privileges, before processing requests.

    All failures are fatal to the worker. Existing Docker filters remain in force.
    """
    if sys.platform != "linux" or sys.byteorder != "little" or c.sizeof(c.c_void_p) != 8:
        raise RuntimeError("Unsupported session worker platform")
    uids = os.getresuid()
    if (uids != (0, 0, 0) if runc_root else 0 in uids) or len(os.listdir("/proc/self/task")) != 1:
        raise RuntimeError("Unexpected session worker identity or thread count")
    if runc_root and not deny_namespace_changes:
        raise RuntimeError("Root session requires namespace restrictions")
    code = _filter(os.uname().machine, deny_namespace_changes, deny_mounts)
    program = _Program(len(code), code)
    libc = c.CDLL(None, use_errno=True)
    prctl = libc.prctl
    prctl.argtypes = [c.c_int, c.c_ulong, c.c_ulong, c.c_ulong, c.c_ulong]
    prctl.restype = c.c_int
    if prctl(_PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise OSError(c.get_errno(), "Cannot prevent acquiring privileges")
    if runc_root:
        # Linux capability ABI v3 stores 64 bits in two 32-bit records.
        # Clear the permitted set before exec can inherit the supervisor's powers.
        header = _CapabilityHeader(0x20080522, 0)
        if libc.capset(c.byref(header), (_CapabilityData * 2)()) != 0:
            raise OSError(c.get_errno(), "Cannot drop root session capabilities")
    if prctl(_PR_SET_SECCOMP, _SECCOMP_MODE_FILTER, c.addressof(program), 0, 0) != 0:
        raise OSError(c.get_errno(), "Cannot install session filesystem statistics filter")
    # Check the effective native ABI in the same process that will run the job.
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for query, target in ((os.statvfs, "/"), (os.fstatvfs, fd)):
            try:
                query(target)
            except OSError as exc:
                if exc.errno == errno.EPERM:
                    continue
                raise
            raise RuntimeError("Session filesystem statistics filter is inactive")
    finally:
        os.close(fd)
