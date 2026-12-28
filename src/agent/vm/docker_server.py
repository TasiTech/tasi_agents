"""Local controller for sibling Docker containers. Only this service hosts the Docker client."""
import asyncio
import contextlib
import logging
import os
import signal
from dataclasses import asdict

from . import controller_socket
from .docker_backend import DOCKER, DockerBackend
from .docker_images import ImageHandler
from .node import NodeLimits, VMNode
from .resources import DEFAULT_RESOURCES
from .server import NodeServer
from .wire import MAX_LINE


class SessionConnector:
    def __init__(self, node):
        self.node = node
        self.watchers = set()

    async def _reap(self, proc):
        # The manager closes stdout after sending its cleanup confirmation.
        try:
            await asyncio.wait_for(proc.stdin.wait_closed(), self.node.limits.run_seconds + 35)
            await asyncio.wait_for(proc.wait(), 10)
        except (OSError, TimeoutError):
            if proc.returncode is None:
                with contextlib.suppress(ProcessLookupError):
                    proc.kill()
                await proc.wait()

    async def __call__(self, lease):
        machine = await asyncio.to_thread(self.node.machine_for_lease, lease)
        cid = await asyncio.to_thread(self.node.backend.container_id, machine)
        proc = await asyncio.create_subprocess_exec(
            *DOCKER, "exec", "-i", "--user", "0:0", cid, "python", "-I", "-B",
            "/opt/tasi/session_manager.py", "run",
            env={"HOME": "/nonexistent", "PATH": "/usr/bin:/bin", "LANG": "C"},
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=MAX_LINE,
        )
        watcher = asyncio.create_task(self._reap(proc))
        self.watchers.add(watcher)
        watcher.add_done_callback(self.watchers.discard)
        return proc.stdout, proc.stdin


async def main():
    os.umask(0o077)
    owner = os.getenv("TASI_DEV_EXECUTION_SOCKET_UID")
    socket_uid = int(owner) if owner is not None else None
    if socket_uid is not None and not 0 <= socket_uid < 2**32 - 1:
        raise ValueError("Invalid development socket owner")
    backend = DockerBackend(image=os.environ["TASI_WORKER_IMAGE"], resources=DEFAULT_RESOURCES,
                            deployment=os.environ["TASI_DEPLOYMENT_ID"],
                            sandbox_mode=os.getenv("TASI_DOCKER_RUNTIME", "kata"),
                            allow_native=socket_uid is None)
    limits = NodeLimits()
    node = VMNode("/var/lib/tasi-execution", backend, limits,
                  resource_caps={"vcpus": 4, "memory_mib": 8192, "data_gib": 20})
    stop = asyncio.Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set)
    capacity = limits.max_total_pending + limits.max_vms * limits.max_sessions
    runtimes = ["docker", "native"] if backend.native_ready else ["docker"]
    service = NodeServer(node, capacity, asdict(limits), SessionConnector(node), runtimes=runtimes,
                         image_handler=ImageHandler(backend), isolation_ready=backend.isolation_ready)
    path = controller_socket()
    try:
        # Only after acquiring the exclusive ledger lock may we replace a stale socket.
        if path.is_socket():
            path.unlink()
        endpoint = await asyncio.start_unix_server(service.handle, path=path, limit=MAX_LINE)
        async with endpoint:
            path.chmod(0o600)
            if socket_uid is not None:
                os.chown(path, socket_uid, -1)
            while not stop.is_set():
                await asyncio.to_thread(node.reap)
                with contextlib.suppress(TimeoutError):
                    await asyncio.wait_for(stop.wait(), 10)
    finally:
        if path.is_socket():
            path.unlink()
        service.admission.shutdown(wait=False, cancel_futures=True)
        await asyncio.to_thread(node.close)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
