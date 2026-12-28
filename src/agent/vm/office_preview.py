"""Render one Office file with the user's isolated execution worker."""
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import uuid

from . import wire
from .transfer import _Receiver, _send

OFFICE_SUFFIXES = frozenset({".docx", ".xlsx", ".pptx"})
MAX_INPUT = 16 * 1024 * 1024
MAX_PDF = 24 * 1024 * 1024
_PRINT_JOB = "OfficePreview"
_FILE = "preview"
_PDF = _FILE + ".pdf"
_ADMISSION = threading.BoundedSemaphore(2)


def _source_name(suffix: str) -> str:
    if suffix not in OFFICE_SUFFIXES:
        raise ValueError("Unsupported Office file")
    return _FILE + suffix


def render_in_sandbox(user_id: str, suffix: str, source: bytes) -> bytes:
    from . import authorize, docker_execution, settings

    name = _source_name(suffix)
    if not 0 < len(source) <= MAX_INPUT:
        raise ValueError("Office preview input is too large")
    authorize(user_id)
    if not _ADMISSION.acquire(blocking=False):
        raise RuntimeError("Office preview is busy")
    try:
        execution = settings.execution()
        # Office rendering needs the bundled fonts and LibreOffice libraries.
        # Session images and their network policy belong to interactive work.
        if docker_execution():
            execution = execution.model_copy(update={
                "runtime": "docker", "archive_id": None,
                "docker": {"user": "agent", "network": False, "gpu_count": 0},
            })
        return _request_preview(user_id, name, suffix, source, execution.run_fields())
    finally:
        _ADMISSION.release()


def _request_preview(user_id, name, suffix, source, run_fields):
    deadline = time.monotonic() + 38
    with tempfile.TemporaryDirectory(prefix="tasi-office-api-") as directory:
        root = Path(directory)
        inputs = root / "input"
        inputs.mkdir()
        (inputs / name).write_bytes(source)
        output_dir = root / "output"
        output_dir.mkdir()
        output = _Receiver(output_dir, "artifact", MAX_PDF)
        with wire.connect() as sock, sock.makefile("rb") as reader:
            sock.settimeout(5)
            sock.sendall(wire.encode({
                **run_fields, "user_id": user_id, "session_id": "internal-office-preview",
                "run_id": "office-" + uuid.uuid4().hex,
                "config": {"agent_class": _PRINT_JOB, "suffix": suffix},
            }))
            sent = done = False
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Office preview timed out")
                sock.settimeout(remaining)
                frame = wire.read(reader)
                operation = frame["type"]
                if operation == "tick":
                    continue
                if operation == "inputs" and not sent:
                    for item in _send(inputs, "input", MAX_INPUT, {}):
                        sock.sendall(wire.encode({"type": "reply", "value": item}))
                    sock.sendall(wire.encode({"type": "end"}))
                    sent = True
                elif operation == "artifact" and sent and not done and frame.get("relative_path") == _PDF:
                    output.receive(frame)
                elif operation == "done" and sent and not done:
                    output.finish()
                    done = True
                elif operation == "released" and done and set(output.complete) == {_PDF}:
                    content = (output_dir / _PDF).read_bytes()
                    if not content.startswith(b"%PDF-"):
                        raise ValueError("Invalid PDF preview")
                    return content
                else:
                    raise RuntimeError("Office preview worker did not complete")


def convert_in_worker(channel, suffix: str) -> None:
    name = _source_name(suffix)
    # The supervisor mounts a private scratch directory for the unprivileged
    # worker. Keep both the input and LibreOffice profile out of the session.
    with tempfile.TemporaryDirectory(prefix="tasi-office-worker-") as directory:
        root = Path(directory)
        receiver = _Receiver(root, "input", MAX_INPUT)
        channel.send({"type": "inputs"})
        while True:
            frame = wire.read(channel.reader)
            if frame["type"] == "end":
                break
            if frame["type"] != "reply" or frame["value"].get("relative_path") != name:
                raise ValueError("Unexpected Office preview input")
            receiver.receive(frame["value"])
        receiver.finish()
        if set(receiver.complete) != {name}:
            raise ValueError("Missing Office preview input")

        out = root / "output"
        out.mkdir()
        profile = root / "profile"
        (profile / "user").mkdir(parents=True)
        (profile / "user" / "registrymodifications.xcu").write_text(
            '<?xml version="1.0"?><oor:items xmlns:oor="http://openoffice.org/2001/registry">'
            '<item oor:path="/org.openoffice.Office.Common/Security/Scripting">'
            '<prop oor:name="MacroSecurityLevel" oor:op="fuse"><value>3</value></prop>'
            '</item></oor:items>', encoding="utf-8",
        )
        (root / "home").mkdir()
        # LibreOfficeKit renders directly without a desktop IPC socket.
        # Keep the original worker process available for protocol replies.
        subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).with_name("office_render.py")),
             str(root / name), str(out / _PDF), str(profile)],
            cwd=root, env={"HOME": str(root / "home"), "TMPDIR": str(root), "LANG": "C.UTF-8",
                           "PATH": "/usr/bin:/bin", "SAL_USE_VCLPLUGIN": "svp"},
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=True, timeout=22,
        )
        result = out / _PDF
        if result.is_symlink() or not result.is_file() or not 0 < result.stat().st_size <= MAX_PDF:
            raise RuntimeError("Office renderer did not produce a usable PDF")
        for item in _send(out, "artifact", MAX_PDF, {}):
            if item["relative_path"] != _PDF:
                raise ValueError("Unexpected renderer output")
            channel.send(item)
    channel.send({"type": "done"})
