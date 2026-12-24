"""Bounded, duplex JSON lines. No code, pickle or platform configuration on the wire."""
import json
import os
import socket
import ssl

MAX_LINE = 8 * 1024 * 1024


def encode(obj):
    data = json.dumps(obj, separators=(",", ":"), allow_nan=False, ensure_ascii=False).encode() + b"\n"
    if len(data) > MAX_LINE:
        raise ValueError("VM message exceeds size limit")
    return data


def decode(line):
    if not line:
        raise EOFError("VM channel closed")
    if len(line) > MAX_LINE or not line.endswith(b"\n"):
        raise ValueError("Invalid VM frame length")
    obj = json.loads(line)
    if not isinstance(obj, dict):
        raise ValueError("Expected a VM message")
    return obj


def read(stream):
    return decode(stream.readline(MAX_LINE + 1))


def tls_context(server=False):
    # Independent CA for this deployment. The node trusts only the platform client CA.
    purpose = ssl.Purpose.CLIENT_AUTH if server else ssl.Purpose.SERVER_AUTH
    context = ssl.create_default_context(purpose, cafile=os.environ["TASI_VM_CA"])
    context.minimum_version = ssl.TLSVersion.TLSv1_3
    context.verify_mode = ssl.CERT_REQUIRED
    context.load_cert_chain(os.environ["TASI_VM_CERT"], os.environ["TASI_VM_KEY"])
    return context


def _dial(host, port):
    try:
        if not host:
            raise ValueError("Missing VM host")
        context = tls_context()
        with socket.create_connection((host, port), timeout=8) as raw:
            channel = context.wrap_socket(raw, server_hostname=host)
        channel.settimeout(45)
        return channel
    except (KeyError, OSError, ValueError) as exc:
        raise RuntimeError("Virtual machine service unavailable. Check the node and mutual TLS configuration.") from exc


def connect():
    # Only the Web service reads the platform database, never the guest or node.
    from . import controller_socket, docker_execution
    if docker_execution():
        channel = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            channel.settimeout(8)
            channel.connect(str(controller_socket()))
            channel.settimeout(45)
            return channel
        except OSError as exc:
            channel.close()
            raise RuntimeError("Docker execution controller unavailable") from exc
    from .settings import current
    node = current().node
    return _dial(node.host, node.port)


def _request(sock, operation, **params):
    with sock.makefile("rb") as reader:
        sock.settimeout(12)
        sock.sendall(encode({"type": operation, **params}))
        row = read(reader)
        if row.get("type") != "result":
            raise RuntimeError("VM manager rejected operation: " + str(row.get("code", "unavailable"))[:48])
        return row["result"]


def admin(operation, **params):
    with connect() as sock:
        return _request(sock, operation, **params)


class SnapshotError(RuntimeError):
    pass


def snapshot_image(user_id, generation, reference, stream, limit):
    with connect() as sock, sock.makefile("rb") as reader:
        sock.settimeout(420)
        sock.sendall(encode({"type": "snapshot_image", "user_id": user_id,
                             "generation": generation, "reference": reference}))
        message = read(reader)
        size = message.get("size")
        if message.get("type") != "archive" or type(size) is not int or size <= 0:
            raise SnapshotError(message.get("code", "unavailable"))
        if size > limit:
            raise SnapshotError("size")
        sock.settimeout(30)
        while size:
            block = reader.read(min(1024 * 1024, size))
            if not block:
                raise SnapshotError("unavailable")
            stream.write(block)
            size -= len(block)
        stream.seek(0)


def prepare_image(archive_id, stream):
    """Stream one verified archive to the local controller, never to a remote VM."""
    from . import docker_execution
    if not docker_execution():
        raise RuntimeError("Docker controller unavailable")
    size = stream.seek(0, os.SEEK_END)
    stream.seek(0)
    with connect() as sock, sock.makefile("rb") as reader:
        sock.settimeout(900)
        sock.sendall(encode({"type": "prepare_image", "archive_id": archive_id, "size": size}))
        row = read(reader)
        if row.get("type") == "upload":
            while block := stream.read(1024 * 1024):
                sock.sendall(block)
            row = read(reader)
        if row.get("type") == "error" and row.get("code") == "image":
            raise ValueError("Docker image validation failed")
        if row != {"type": "ready", "archive_id": archive_id}:
            raise RuntimeError("Docker image preparation unavailable")


def prepare_stored_image(archive_id):
    from src.agent.sandbox import sandbox_service
    with sandbox_service.vm_image_store().export(archive_id) as (_, stream):
        prepare_image(archive_id, stream)


def probe(host, port):
    """Confirm mutual TLS and the VM management protocol without changing the active node."""
    with _dial(host, port) as sock:
        result = _request(sock, "instances")
        if not (isinstance(result, dict) and isinstance(result.get("instances"), list)
                and isinstance(result.get("limits"), dict)):
            raise ValueError("Unexpected VM manager response")
