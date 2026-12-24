"""Privately bound mTLS service on one Linux virtualization host. No Web imports."""
import asyncio
import contextlib
import json
import logging
import re
import socket
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from .hypervisor import valid_image_id
from .resources import validate_resources
from .wire import MAX_LINE, decode, encode, tls_context

LOG = logging.getLogger("tasi.vm")


class StreamTimeout(TimeoutError):
    code = "stream_timeout"


async def send(writer, value):
    writer.write(encode(value))
    try:
        await asyncio.wait_for(writer.drain(), 12)
    except TimeoutError as exc:
        raise StreamTimeout("VM stream write timed out") from exc


async def guest_socket(lease):
    """Only the CID from the hypervisor is used. The caller cannot select an address."""
    deadline = min(lease.expires_at, time.time() + 90)
    while time.time() < deadline:
        sock = socket.socket(socket.AF_VSOCK, socket.SOCK_STREAM)
        sock.settimeout(2)
        try:
            await asyncio.to_thread(sock.connect, (lease.cid, 9700))
            sock.setblocking(False)
            return await asyncio.open_connection(sock=sock, limit=MAX_LINE)
        except OSError:
            sock.close()
            await asyncio.sleep(0.5)
        except BaseException:
            sock.close()
            raise
    raise TimeoutError("Guest startup timeout")


class NodeServer:
    def __init__(self, node, capacity, limits, connector=guest_socket, *, runtimes=None, image_handler=None,
                 isolation_ready=None):
        self.node, self.connector = node, connector
        self.image_handler = image_handler
        self.limits = {**limits, **getattr(node, "resources", {})}
        if runtimes is None:
            runtimes = ["docker"]
        if (not isinstance(runtimes, list) or not runtimes
                or any(item not in ("docker", "native") for item in runtimes)
                or len(set(runtimes)) != len(runtimes)):
            raise ValueError("Expected a non-empty list of unique docker/native runtimes")
        self.runtimes = list(runtimes)
        self.isolation_ready = isolation_ready
        self.capacity, self.active = capacity, 0
        # A full waiting queue must not starve cleanup and lease heartbeats.
        self.admission = ThreadPoolExecutor(max_workers=capacity, thread_name_prefix="vm-admission")

    async def handle(self, reader, writer):
        try:
            first = decode(await asyncio.wait_for(reader.readline(), 10))
            operation = first.get("type")
            if self.isolation_ready is not None:
                if operation == "isolation":
                    await send(writer, {"type": "result", "result": self.isolation_ready is True})
                    return
                if self.isolation_ready is not True and operation not in ("instances", "stop", "cancel"):
                    await send(writer, {"type": "error", "code": "unavailable"})
                    return
            if (any(key in first for key in ("image", "image_id", "image_tag", "docker_image", "tag"))
                    or ("archive_id" in first and operation not in ("run_image", "prepare_image", "run_docker"))
                    or ("docker" in first and operation != "run_docker")):
                await send(writer, {"type": "error", "code": "image"})
                return
            policy = None
            backend = getattr(self.node, "backend", None)
            caps = getattr(backend, "docker_capabilities", None)
            if operation == "run_docker":
                if caps is None:
                    await send(writer, {"type":"error", "code":"runtime"})
                    return
                from .resources import validate_docker
                try:
                    policy = validate_docker(first.pop("docker", None), caps)
                except ValueError:
                    await send(writer, {"type":"error", "code":"resources"})
                    return
                if "archive_id" in first:
                    operation = "run_image"
                else:
                    operation = "run_sized" if "resources" in first else "run"
                first["type"] = operation
            elif caps is not None and operation == "run_native":
                policy = {"user":"agent", "network":False, "gpu_count":0}
            if operation in ("prepare_image", "run_image"):
                if self.image_handler is None or "docker" not in self.runtimes:
                    await send(writer, {"type": "error", "code": "image"})
                    return
                if operation == "prepare_image":
                    await self.image_handler(first, reader, writer)
                    return
            if operation == "snapshot_image" and self.image_handler is not None:
                await self.image_handler.snapshot(self.node, first, writer)
                return
            if "resources" in first and operation not in ("run_sized", "run_native", "run_image"):
                await send(writer, {"type": "error", "code": "resources"})
                return
            if operation == "instances":
                items = await asyncio.to_thread(self.node.instances)
                result = {"instances": items, "limits": self.limits,
                          "resource_caps": getattr(self.node, "resource_caps", {}),
                          "runtimes": self.runtimes}
                if self.isolation_ready is not None:
                    result["isolation_ready"] = self.isolation_ready is True
                    result["sandbox_mode"] = getattr(backend, "sandbox_mode", "kata")
                if self.image_handler is not None:
                    result["can_save_images"] = self.isolation_ready is True
                if caps is not None:
                    result["docker_capabilities"] = caps
            elif operation == "stop":
                result = await asyncio.to_thread(self.node.stop, first["user_id"])
            elif operation == "cancel":
                result = await asyncio.to_thread(self.node.cancel, first["user_id"], first["run_id"])
            elif operation in ("run", "run_sized", "run_native", "run_image"):
                runtime = "native" if operation == "run_native" else "docker"
                if runtime not in self.runtimes:
                    await send(writer, {"type": "error", "code": "runtime"})
                    return
                if self.active >= self.capacity:
                    await send(writer, {"type": "error", "code": "capacity"})
                    return
                requested = None
                if operation == "run_sized" or "resources" in first:
                    try:
                        requested = validate_resources(first.pop("resources", None))
                    except ValueError:
                        await send(writer, {"type": "error", "code": "resources"})
                        return
                if operation in ("run_sized", "run_image"):
                    first["type"] = "run"
                self.active += 1
                try:
                    image = None
                    if operation == "run_image":
                        archive = first.pop("archive_id", None)
                        if isinstance(archive, str) and re.fullmatch("[0-9a-f]{64}", archive):
                            try:
                                image = await asyncio.get_running_loop().run_in_executor(
                                    self.admission, self.node.backend.resolve_image, archive)
                            except Exception as exc:
                                LOG.warning("Image resolution failed (%s)", type(exc).__name__)
                        if not valid_image_id(image):
                            await send(writer, {"type": "error", "code": "image"})
                            return
                    await self.run(first, reader, writer, requested, image, policy)
                finally:
                    self.active -= 1
                return
            else:
                await send(writer, {"type": "error", "code": "invalid"})
                return
            await send(writer, {"type": "result", "result": result})
        except Exception as exc:
            # Do not return host diagnostics, guest payloads or certificate paths.
            LOG.warning("Node operation failed (%s)", type(exc).__name__)
            with contextlib.suppress(Exception):
                await send(writer, {"type": "error", "code": getattr(exc, "code", "unavailable")})
        finally:
            writer.close()

    async def run(self, first, reader, writer, resources=None, image=None, policy=None):
        stopped = threading.Event()
        node = self.node
        acquire = node.acquire if resources is None else partial(node.acquire, resources=resources)
        if image is not None:
            acquire = partial(acquire, image=image)
        if policy is not None:
            acquire = partial(acquire, docker=policy)
        pending = asyncio.get_running_loop().run_in_executor(
            self.admission, acquire, first["user_id"], first["session_id"], first["run_id"], stopped.is_set
        )
        lease = guest = None
        sent = released = False
        tasks = []
        try:
            while not pending.done():
                await asyncio.wait([pending], timeout=5)
                if reader.at_eof():
                    stopped.set()
                if not stopped.is_set():
                    await send(writer, {"type": "tick"})
            lease = await pending
            if stopped.is_set():
                return

            async def watch():
                while True:
                    if reader.at_eof() or not await asyncio.to_thread(node.heartbeat, lease):
                        raise ConnectionAbortedError("Lease cancelled")
                    await send(writer, {"type": "tick"})
                    await asyncio.sleep(10)

            guard = asyncio.create_task(watch())
            opening = asyncio.create_task(self.connector(lease))
            tasks.extend([guard, opening])
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            if guard.done():
                await guard
            try:
                upstream, guest = await opening
            except (OSError, TimeoutError):
                # A running domain that never starts its trusted guest service
                # cannot be put into the warm pool.
                await asyncio.to_thread(node.disconnect, lease)
                lease = None
                raise
            tasks.remove(opening)
            sent = True
            await send(guest, first)

            async def to_vm():
                while True:
                    reply = decode(await reader.readline())
                    if reply.get("type") not in {"reply", "delta", "end"}:
                        raise ConnectionAbortedError("Cancelled or invalid")
                    await send(guest, reply)

            async def from_vm():
                nonlocal released
                total = 0
                while True:
                    line = await upstream.readline()
                    total += len(line)
                    if total > 64 * 1024 * 1024:
                        raise ValueError("Guest output budget exceeded")
                    message = decode(line)
                    if message.get("type") == "released":
                        released = True
                        return
                    if message.get("type") not in {"chunk", "model", "review", "artifact", "done", "error", "kb", "inputs", "tool_status"}:
                        raise ValueError("Unknown guest operation")
                    if message["type"] in {"model", "review", "kb", "inputs", "done"}:
                        if not await asyncio.to_thread(node.heartbeat, lease):
                            raise ConnectionAbortedError("Stale task")
                    await send(writer, message)

            outgoing = asyncio.create_task(from_vm())
            tasks.extend([outgoing, asyncio.create_task(to_vm())])
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            if not outgoing.done():
                raise ConnectionAbortedError("Request ended")
            await outgoing
        finally:
            stopped.set()
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            if lease is None:
                with contextlib.suppress(Exception):
                    lease = await asyncio.shield(pending)
            if guest:
                if sent and not released:
                    try:
                        await send(guest, {"type": "cancel"})
                        async with asyncio.timeout(25):
                            while decode(await upstream.readline()).get("type") != "released":
                                pass
                        released = True
                    except Exception:
                        LOG.warning("No cleanup confirmation from guest")
                guest.close()
            if lease:
                callback = node.release if released or not sent else node.disconnect
                confirmed = await asyncio.to_thread(callback, lease)
                if released and not confirmed:
                    raise ConnectionAbortedError("Lease no longer current")
        if released:
            await send(writer, {"type": "released"})


async def main(config):
    from dataclasses import asdict
    from .hypervisor import LibvirtBackend
    from .node import VMNode, NodeLimits

    limits = NodeLimits(**config.get("limits", {}))
    node = VMNode(config["state_dir"], LibvirtBackend(**config["hypervisor"]), limits,
                  resource_caps=config.get("resource_caps"))
    capacity = min(256, limits.max_total_pending + limits.max_vms * limits.max_sessions)
    server = NodeServer(node, capacity, asdict(limits), runtimes=config.get("runtimes"))
    try:
        endpoint = await asyncio.start_server(
            server.handle, config.get("bind", "127.0.0.1"), config.get("port", 9743),
            ssl=tls_context(server=True), limit=MAX_LINE, ssl_handshake_timeout=8
        )
        async with endpoint:
            while True:
                await asyncio.to_thread(node.reap)
                await asyncio.sleep(10)
    finally:
        server.admission.shutdown(wait=False, cancel_futures=True)
        node.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
