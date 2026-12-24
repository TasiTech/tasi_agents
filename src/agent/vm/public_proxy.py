"""HTTP(S) and opt-in SSH over a private stdio link. Only the gateway has a network."""
import asyncio
import contextlib
import ipaddress
import re
import socket
import struct
import sys
import time
import urllib.parse


CHUNK = 32768
LIMIT = 24
HEADER = struct.Struct("!II")
CONNECTED = b"HTTP/1.1 200 Connection established\r\n\r\n"
DENIED = b"HTTP/1.1 403 Forbidden\r\nConnection: close\r\nContent-Length: 0\r\n\r\n"
FAILED = b"HTTP/1.1 502 Bad Gateway\r\nConnection: close\r\nContent-Length: 0\r\n\r\n"
PRIVATE = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def request(header):
    line, *fields = header[:-4].split(b"\r\n")
    method, target, version = line.decode("ascii").split(" ")
    if version not in ("HTTP/1.0", "HTTP/1.1") or not re.fullmatch("[A-Z]+", method):
        raise ValueError
    tunnel = method in ("CONNECT", "SSH")
    url = urllib.parse.urlsplit(("https://" if tunnel else "") + target)
    host = url.hostname or ""
    if (not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host) or url.username is not None
            or url.fragment or any(ord(c) < 33 or ord(c) > 126 for c in target)):
        raise ValueError
    # urlsplit validates the upper bound when reading .port.
    port = url.port
    if port == 0 or url.netloc.endswith(":"):
        raise ValueError
    if tunnel:
        if port is None or url.path or url.query:
            raise ValueError
        return host, port, None
    if url.scheme != "http":
        raise ValueError
    port = port or 80
    authority = host if port == 80 else f"{host}:{port}"
    path = url.path or "/"
    if url.query:
        path += "?" + url.query
    output = [f"{method} {path} {version}".encode(), f"Host: {authority}".encode(), b"Connection: close"]
    for field in fields:
        key, sep, value = field.partition(b":")
        if not sep or not re.fullmatch(rb"[A-Za-z0-9!#$%&'*+.^_|~-]+", key) or b"\n" in value or b"\r" in value:
            raise ValueError
        if key.lower() not in (b"host", b"connection", b"upgrade") and not key.lower().startswith(b"proxy-"):
            output.append(field)
    return host, port, b"\r\n".join(output) + b"\r\n\r\n"


async def connect(host, port, blocked, allowed=(), *, host_ips=(), endpoints=()):
    # Resolve once and connect to the exact checked IPv4 address. No DNS
    # retries by hostname, HTTP redirects, proxy environment or IPv6 aliases.
    records = await asyncio.get_running_loop().getaddrinfo(
        host, port, family=socket.AF_INET, type=socket.SOCK_STREAM)
    ips = [ipaddress.IPv4Address(record[4][0]) for record in records]
    if not ips:
        raise ValueError
    for ip in ips:
        if (ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local
                or any(ip in net for net in blocked)):
            raise ValueError
        if any(ip == address and start <= port <= end for address, start, end in endpoints):
            continue
        if any(ip in net for net in host_ips) or not (ip.is_global or any(ip in net for net in allowed)):
            raise ValueError
    return await asyncio.open_connection(str(ips[0]), port, family=socket.AF_INET)


async def ssh_identification(reader, *, server):
    # RFC 4253 section 4.2. Some appliances send a short notice before
    # their identification. Never relay these lines or accept them from clients.
    for _ in range(9 if server else 1):
        line = await reader.readuntil(b"\n")
        if len(line) > 255 or b"\0" in line:
            raise ValueError
        if line.startswith(b"SSH-"):
            if not re.fullmatch(rb"SSH-2\.0-[!-~]+(?: [ -~]*)?\r?\n", line):
                raise ValueError
            return line
    raise ValueError


class Link:
    def __init__(self, output, blocked, allowed=(), ssh=False, *, host_ips=(), endpoints=()):
        self.output = output
        self.blocked = blocked
        self.allowed = allowed
        self.ssh = ssh
        self.host_ips = host_ips
        self.endpoints = endpoints
        self.channels = {}
        self.seq = 0

    async def send(self, key, data):
        self.output.write(HEADER.pack(key, len(data)) + data)
        await asyncio.wait_for(self.output.drain(), 30)

    async def forward(self, key, reader, writer):
        try:
            while data := await asyncio.wait_for(reader.read(CHUNK), 120):
                await self.send(key, data)
        except (OSError, asyncio.TimeoutError):
            pass
        finally:
            self.channels.pop(key, None)
            writer.close()
            await self.send(key, b"")

    async def accept(self, reader, writer):
        if len(self.channels) >= LIMIT:
            writer.close()
            return
        try:
            first = await asyncio.wait_for(reader.read(CHUNK), 10)
        except OSError:
            first = b""
        if not first or len(self.channels) >= LIMIT:
            writer.close()
            return
        self.seq += 1
        key = self.seq
        self.channels[key] = writer
        await self.send(key, first)
        await self.forward(key, reader, writer)

    async def gateway(self, key, incoming):
        try:
            async with asyncio.timeout(15):
                header = await incoming.readuntil(b"\r\n\r\n")
                host, port, prefix = request(header)
                ssh = header.startswith(b"SSH ")
                if ssh and not self.ssh:
                    raise ValueError
                reader, writer = await connect(host, port, self.blocked, self.allowed,
                                               host_ips=self.host_ips, endpoints=() if ssh else self.endpoints)
        except (ValueError, UnicodeError, asyncio.LimitOverrunError):
            await self.send(key, DENIED)
        except (OSError, asyncio.IncompleteReadError):
            await self.send(key, FAILED)
        else:
            if self.channels.get(key) is not incoming:
                writer.close()
                return
            if prefix is None:
                try:
                    if ssh:
                        # Require SSH on both ends before relaying binary traffic.
                        banner = await asyncio.wait_for(ssh_identification(reader, server=True), 10)
                        await self.send(key, CONNECTED + banner)
                        prefix = await asyncio.wait_for(ssh_identification(incoming, server=False), 10)
                    else:
                        # CONNECT remains TLS-only, even if SSH is enabled.
                        await self.send(key, CONNECTED)
                        prefix = await asyncio.wait_for(incoming.readexactly(6), 10)
                        if (prefix[:2] != b"\x16\x03" or prefix[2] not in (1, 2, 3)
                                or not 4 <= int.from_bytes(prefix[3:5], "big") <= 16384 or prefix[5] != 1):
                            raise ValueError
                    if self.channels.get(key) is not incoming:
                        raise ValueError
                except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError, ValueError):
                    writer.close()
                    self.channels.pop(key, None)
                    await self.send(key, b"")
                    return
            writer.write(prefix)
            self.channels[key] = writer
            # Data received together with the header or during DNS resolution.
            incoming.feed_eof()
            writer.write(await incoming.read())
            await self.forward(key, reader, writer)
            return
        self.channels.pop(key, None)
        await self.send(key, b"")

    async def pump(self, stream):
        tasks = set()
        while True:
            key, n = HEADER.unpack(await stream.readexactly(HEADER.size))
            if not key or n > CHUNK:
                raise ValueError("Invalid relay frame")
            data = await stream.readexactly(n)
            target = self.channels.get(key)
            if target is None:
                if not data or self.blocked is None or key <= self.seq:
                    continue
                self.seq = key
                if len(self.channels) >= LIMIT:
                    await self.send(key, b"")
                    continue
                target = self.channels[key] = asyncio.StreamReader(limit=CHUNK)
                task = asyncio.create_task(self.gateway(key, target))
                tasks.add(task)
                task.add_done_callback(tasks.discard)
            if isinstance(target, asyncio.StreamReader):
                if data:
                    target.feed_data(data)
                    if len(target._buffer) > CHUNK * 4:
                        raise ValueError("Excessive pending HTTP data")
                else:
                    self.channels.pop(key, None)
                    target.feed_eof()
            elif data:
                try:
                    target.write(data)
                    await asyncio.wait_for(target.drain(), 30)
                except OSError:
                    target.close()
            else:
                target.close()


async def main():
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    await loop.connect_read_pipe(lambda: asyncio.StreamReaderProtocol(reader), sys.stdin.buffer)
    transport, protocol = await loop.connect_write_pipe(asyncio.streams.FlowControlMixin, sys.stdout.buffer)
    writer = asyncio.StreamWriter(transport, protocol, None, loop)
    if sys.argv[1] == "gateway":
        blocked = []
        allowed = []
        host_ips = []
        endpoints = set()
        ssh = False
        for entry in sys.argv[2:]:
            if entry == "--ssh":
                ssh = True
            elif entry.startswith("--private="):
                subnet = ipaddress.IPv4Network(entry.removeprefix("--private="))
                if not any(subnet.subnet_of(net) for net in PRIVATE):
                    raise ValueError("Unexpected private network")
                allowed.append(subnet)
            elif entry.startswith("--host="):
                host_ips.append(ipaddress.IPv4Network(entry.removeprefix("--host=")))
            elif entry.startswith("--private-endpoint="):
                address, ports = entry.removeprefix("--private-endpoint=").split(":")
                ip = ipaddress.IPv4Address(address)
                first, _, last = ports.partition("-")
                start, end = int(first), int(last or first)
                if not 1 <= start <= end <= 65535 or not any(ip in net for net in PRIVATE):
                    raise ValueError("Unexpected private endpoint")
                endpoints.add((ip, start, end))
            else:
                blocked.append(ipaddress.IPv4Network(entry))
        if not blocked:
            raise ValueError("Deployment network exclusions are required")
        await Link(writer, blocked, allowed, ssh, host_ips=host_ips, endpoints=endpoints).pump(reader)
    elif sys.argv[1] == "guest":
        link = Link(writer, None)
        async with await asyncio.start_server(link.accept, "127.0.0.1", 18080):
            await link.pump(reader)


def ssh_proxy(host, port):
    """OpenSSH ProxyUseFdpass helper. Hand off the guest socket, never credentials."""
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host) or not 1 <= int(port) <= 65535:
        raise ValueError("Invalid SSH destination")
    with socket.create_connection(("127.0.0.1", 18080), timeout=30) as sock:
        sock.sendall(f"SSH {host}:{int(port)} HTTP/1.1\r\n\r\n".encode("ascii"))
        # Leave the server identification in the socket for OpenSSH.
        with sock.makefile("rb", buffering=0) as response:
            status = response.readline(128)
            if status.startswith(b"HTTP/1.1 403 "):
                raise ValueError("SSH or this destination is disabled by sandbox policy")
            if status != CONNECTED[:-2] or response.readline(2) != b"\r\n":
                raise ValueError("SSH service unavailable. Check the destination and port")
        sock.settimeout(None)
        with socket.socket(fileno=sys.stdout.fileno()) as client:
            socket.send_fds(client, [b"\0"], [sock.fileno()])


def probe():
    for _ in range(60):
        try:
            with socket.create_connection(("127.0.0.1", 18080), timeout=6) as sock:
                sock.sendall(b"CONNECT 127.0.0.1:443 HTTP/1.1\r\n\r\n")
                if sock.makefile("rb").readline(64) != b"HTTP/1.1 403 Forbidden\r\n":
                    raise RuntimeError("Gateway is not filtering local addresses")
                return
        except ConnectionRefusedError:
            time.sleep(0.1)
    raise RuntimeError("Guest proxy did not start")


if __name__ == "__main__":
    if sys.argv[1:2] == ["ssh"]:
        try:
            ssh_proxy(*sys.argv[2:])
        except (OSError, ValueError) as exc:
            raise SystemExit(str(exc)) from None
        raise SystemExit(0)
    if sys.argv[1:] == ["probe"]:
        probe()
        raise SystemExit(0)
    with contextlib.suppress(asyncio.IncompleteReadError, BrokenPipeError):
        asyncio.run(main())
