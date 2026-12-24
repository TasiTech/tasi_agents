import asyncio
import ipaddress
import os
from pathlib import Path
import socket
import subprocess
import sys
from unittest.mock import AsyncMock, Mock

import pytest

from src.agent.vm import docker_backend as docker, public_proxy as proxy, session_manager as manager


def test_normalize_http_and_https():
    host, port, payload = proxy.request(
        b"GET http://example.org/pkg?a=1 HTTP/1.1\r\nHost: wrong\r\nProxy-Authorization: private\r\n\r\n")
    assert (host, port) == ("example.org", 80)
    assert payload == b"GET /pkg?a=1 HTTP/1.1\r\nHost: example.org\r\nConnection: close\r\n\r\n"
    assert proxy.request(b"CONNECT example.org:443 HTTP/1.1\r\n\r\n") == ("example.org", 443, None)
    assert proxy.request(b"CONNECT example.org:18443 HTTP/1.1\r\n\r\n") == ("example.org", 18443, None)
    host, port, payload = proxy.request(b"GET http://example.org:8080/mcp HTTP/1.1\r\nHost: wrong\r\n\r\n")
    assert (host, port) == ("example.org", 8080)
    assert b"Host: example.org:8080\r\n" in payload


@pytest.mark.parametrize("line", [
    b"CONNECT site.test:0", b"CONNECT site.test:443/a", b"CONNECT [::1]:443",
    b"GET /", b"GET ftp://site.test/a", b"GET http://user@site.test",
    b"GET http://site.test:65536/path", b"GET http://site.test\rHost:local",
    b"CONNECT example.org", b"CONNECT example.org:65536", b"GET http://example.org:0/mcp",
    b"SSH site.test", b"SSH site.test:0", b"SSH site.test:65536", b"SSH user@site.test:22",
    b"SSH site.test:22/path", b"SSH site.test:22?option=1", b"SSH [::1]:22",
])
def test_block_unexpected_requests(line):
    with pytest.raises(ValueError):
        proxy.request(line + b" HTTP/1.1\r\n\r\n")


@pytest.mark.parametrize("payload,allowed", [
    (b"\x16\x03\x01\x00\x05\x01\x00\x00\x01\x00", True),
    (b"plain text", False),
    (b"SSH-2.0-OpenSSH_9.0\r\n", False),
])
def test_connect_custom_port_requires_tls_after_ack(monkeypatch, payload, allowed):
    async def check():
        upstream = asyncio.StreamReader()
        upstream.feed_eof()
        writer = Mock()
        dial = AsyncMock(return_value=(upstream, writer))
        monkeypatch.setattr(proxy, "connect", dial)
        link = proxy.Link(None, [], ssh=True)
        request = link.channels[1] = asyncio.StreamReader()
        request.feed_data(b"CONNECT service.example:18443 HTTP/1.1\r\n\r\n")

        async def send(key, data):
            if data.startswith(b"HTTP/1.1 200"):
                request.feed_data(payload[:2])
                request.feed_data(payload[2:])

        link.send = send
        await asyncio.wait_for(link.gateway(1, request), 2)
        dial.assert_awaited_once_with("service.example", 18443, [], (), host_ips=(), endpoints=())
        forwarded = b"".join(call.args[0] for call in writer.write.call_args_list)
        assert forwarded == (payload if allowed else b"")
        assert 1 not in link.channels
        writer.close.assert_called_once()
    asyncio.run(check())


@pytest.mark.parametrize("port", [22, 2222, 60000, 65535])
def test_ssh_requires_opt_in_and_reuses_private_network_rules(monkeypatch, port):
    async def check():
        target = "10.1.2.3"
        resolve = AsyncMock(return_value=[(2, 1, 6, "", (target, port))])
        monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", resolve)
        upstream, writer = asyncio.StreamReader(), Mock()
        server = b"SSH-2.0-test\r\n"
        client = b"SSH-2.0-OpenSSH_9.0\r\n"
        upstream.feed_data(b"Welcome!\r\n" + server + b"binary-server")
        upstream.feed_eof()
        dial = AsyncMock(return_value=(upstream, writer))
        monkeypatch.setattr(asyncio, "open_connection", dial)
        permitted = [ipaddress.ip_network("10.1.2.0/24")]
        for link in (proxy.Link(None, [], permitted), proxy.Link(None, [], ssh=True),
                     proxy.Link(None, [ipaddress.ip_network(target)], permitted, ssh=True),
                     proxy.Link(None, [], permitted, ssh=True)):
            link.send = AsyncMock()
            incoming = link.channels[1] = asyncio.StreamReader()
            incoming.feed_data(f"SSH device.test:{port} HTTP/1.1\r\n\r\n".encode())
            incoming.feed_data(client[:3])
            incoming.feed_data(client[3:] + b"binary-client")
            await asyncio.wait_for(link.gateway(1, incoming), 2)
            assert not link.channels
            if not link.ssh:
                resolve.assert_not_called()
            if not link.ssh or link.blocked or not link.allowed:
                dial.assert_not_called()
                link.send.assert_any_await(1, proxy.DENIED)
            else:
                resolve.assert_awaited_with("device.test", port, family=socket.AF_INET, type=socket.SOCK_STREAM)
                dial.assert_awaited_once_with(target, port, family=socket.AF_INET)
                assert b"".join(c.args[0] for c in writer.write.call_args_list) == client + b"binary-client"
                assert b"".join(c.args[1] for c in link.send.await_args_list) == proxy.CONNECTED + server + b"binary-server"
    asyncio.run(check())


@pytest.mark.parametrize("server, client", [
    (b"HTTP/1.1 200 OK\r\n", b"SSH-2.0-test\r\n"),
    (b"SSH-1.5-test\r\n", b"SSH-2.0-test\r\n"),
    (b"SSH-2.0-test\r\n", b"GET / HTTP/1.1\r\n"),
    (b"SSH-2.0-test\r\n", b"SSH-2.0-abc\x00xyz\r\n"),
    (b"SSH-2.0-test\r\n", b"SSH-2.0-" + b"X" * 250 + b"\r\n"),
])
def test_ssh_rejects_unexpected_handshake(monkeypatch, server, client):
    async def check():
        upstream, writer = asyncio.StreamReader(), Mock()
        upstream.feed_data(server)
        upstream.feed_eof()
        monkeypatch.setattr(proxy, "connect", AsyncMock(return_value=(upstream, writer)))
        link = proxy.Link(None, [], ssh=True)
        link.send = AsyncMock()
        incoming = link.channels[1] = asyncio.StreamReader()
        incoming.feed_data(b"SSH device.test:9999 HTTP/1.1\r\n\r\n" + client + b"extra")
        await asyncio.wait_for(link.gateway(1, incoming), 2)
        writer.write.assert_not_called()
        writer.close.assert_called_once()
        assert not link.channels
    asyncio.run(check())


@pytest.mark.parametrize("ip", [
    "127.0.0.1", "0.0.0.0", "10.0.0.1", "172.17.0.1", "192.168.1.1", "169.254.169.254",
    "100.64.0.1", "224.0.0.1", "255.255.255.255", "8.8.8.8",
])
def test_never_dial_internal_or_mixed_dns(monkeypatch, ip):
    async def check():
        resolve = AsyncMock(return_value=[(2, 1, 6, "", (s, 443)) for s in ("1.1.1.1", ip)])
        dial = AsyncMock()
        monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", resolve)
        monkeypatch.setattr(asyncio, "open_connection", dial)
        with pytest.raises(ValueError):
            await proxy.connect("example.org", 18443, [ipaddress.ip_network("8.8.8.8/32")])
        dial.assert_not_called()
        resolve.return_value = resolve.return_value[:1]
        await proxy.connect("example.org", 18443, [])
        dial.assert_awaited_once_with("1.1.1.1", 18443, family=socket.AF_INET)
    asyncio.run(check())


@pytest.mark.skipif(sys.platform != "linux", reason="OpenSSH fd passing requires Unix sockets")
def test_ssh_helper_hands_off_connected_socket_with_banner_intact(monkeypatch):
    banner = b"SSH-2.0-device\r\n"
    guest, gateway = socket.socketpair()
    openssh, child = socket.socketpair()
    with guest, gateway, openssh, child:
        dial = Mock(return_value=guest)
        monkeypatch.setattr(proxy.socket, "create_connection", dial)
        stdout = Mock()
        stdout.fileno.return_value = os.dup(child.fileno())
        monkeypatch.setattr(proxy, "sys", Mock(stdout=stdout))
        gateway.sendall(proxy.CONNECTED + banner)
        proxy.ssh_proxy("device.example", "60222")
        dial.assert_called_once_with(("127.0.0.1", 18080), timeout=30)
        assert gateway.recv(256) == b"SSH device.example:60222 HTTP/1.1\r\n\r\n"
        openssh.settimeout(2)
        _, fds, _, _ = socket.recv_fds(openssh, 1, 1)
        with socket.socket(fileno=fds[0]) as client:
            client.settimeout(2)
            assert client.recv(256) == banner


def test_policy_off_by_default_and_requires_explicit_ipv4_ranges():
    assert not docker._exclusions("")
    assert docker._exclusions("192.0.2.1, 198.51.100.0/24") == ("192.0.2.1/32", "198.51.100.0/24")
    for value in ("*", " ,", "example.org", "::1", "1.2.3.4/24"):
        with pytest.raises(ValueError):
            docker._exclusions(value)


def test_private_access_is_bounded_and_never_overrides_exclusions(monkeypatch):
    async def check():
        resolve = AsyncMock()
        dial = AsyncMock()
        monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", resolve)
        monkeypatch.setattr(asyncio, "open_connection", dial)
        blocked = tuple(map(ipaddress.IPv4Network, ("192.168.3.4", "172.17.0.0/16", "10.9.0.0/16")))
        allowed = tuple(map(ipaddress.IPv4Network, ("192.168.3.0/24", "10.1.1.1", "172.16.0.0/12", "10.9.5.1")))
        for ip, port in [("192.168.3.5", 18443), ("10.1.1.1", 1), ("172.16.0.3", 65535)]:
            resolve.return_value = [(2, 1, 6, "", (ip, port))]
            with pytest.raises(ValueError):
                await proxy.connect("example.test", port, blocked)
            await proxy.connect("example.test", port, blocked, allowed)
            dial.assert_awaited_with(ip, port, family=socket.AF_INET)
        dial.reset_mock()
        for ip in ("192.168.3.4", "172.17.1.1", "10.9.5.1", "10.1.1.2", "127.0.0.1", "169.254.169.254", "100.64.0.1"):
            resolve.return_value = [(2, 1, 6, "", (addr, 18443)) for addr in ("192.168.3.5", ip)]
            with pytest.raises(ValueError):
                await proxy.connect("example.test", 18443, blocked, allowed)
        dial.assert_not_called()

    asyncio.run(check())


def test_host_http_port_range_keeps_other_ports_and_ssh_blocked(monkeypatch):
    async def check():
        ip = ipaddress.IPv4Address("192.168.12.48")
        hosts = [ipaddress.IPv4Network(str(ip))]
        allowed = [ipaddress.IPv4Network("192.168.12.0/24")]
        endpoints = [(ip, 62000, 62010)]
        resolve = AsyncMock(return_value=[(2, 1, 6, "", (str(ip), 62003))])
        dial = AsyncMock()
        monkeypatch.setattr(asyncio.get_running_loop(), "getaddrinfo", resolve)
        monkeypatch.setattr(asyncio, "open_connection", dial)

        for port in (62000, 62003, 62010):
            await proxy.connect(str(ip), port, [], allowed, host_ips=hosts, endpoints=endpoints)
            dial.assert_awaited_with(str(ip), port, family=socket.AF_INET)
        dial.reset_mock()
        for port in (22, 61999, 62011):
            with pytest.raises(ValueError):
                await proxy.connect(str(ip), port, [], allowed, host_ips=hosts, endpoints=endpoints)
        with pytest.raises(ValueError):
            await proxy.connect(str(ip), 62003, hosts, allowed, host_ips=hosts, endpoints=endpoints)

        link = proxy.Link(None, [], allowed, ssh=True, host_ips=hosts, endpoints=endpoints)
        link.send = AsyncMock()
        incoming = link.channels[1] = asyncio.StreamReader()
        incoming.feed_data(b"SSH 192.168.12.48:62003 HTTP/1.1\r\n\r\n")
        await link.gateway(1, incoming)
        link.send.assert_any_await(1, proxy.DENIED)
        dial.assert_not_called()

    asyncio.run(check())


@pytest.mark.parametrize("kind,agent,enabled", [
    ("run", "LoopAgent", True), ("run", "LiveAgent", True), ("run", "WorkflowAgent", True),
    ("run_native", "LoopAgent", False), ("run", "OfficePreview", False), ("run", "McpDiscovery", False),
])
def test_software_layer_uses_trusted_policy_and_is_scoped(monkeypatch, kind, agent, enabled):
    svc = manager.Manager()
    monkeypatch.setattr(svc, "_identity", lambda *_: 10001)
    req = dict(type=kind, user_id="u", session_id="a", config={"agent_class":agent}, TASI_ONLINE_LAYER="f"*64)
    monkeypatch.delenv("TASI_ROOT_LAYER", raising=False)
    monkeypatch.delenv("TASI_SESSION_NETWORK", raising=False)
    first = svc.reserve(req)[1]
    assert first.layer is None and not first.mcp_network
    monkeypatch.setenv("TASI_ROOT_LAYER", "a" * 64)
    monkeypatch.setenv("TASI_SESSION_NETWORK", "1")
    _, task = svc.reserve(dict(req,session_id="b"))
    assert task.layer == (task.work.parent / ("packages-" + "a"*64) if enabled else None)
    assert task.online == enabled
    assert task.mcp_network == (enabled or agent == "McpDiscovery")
    for name in ("TASI_VCPUS", "TASI_MEMORY_MIB", "TASI_WORKSPACE_GIB", "TASI_SESSION_SSH"):
        monkeypatch.setenv(name, "1")
    spawn = Mock()
    monkeypatch.setattr(manager.subprocess, "Popen", spawn)
    with task.start():
        assert spawn.call_args.kwargs["env"].get("TASI_SESSION_SSH") == ("1" if enabled else None)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux proxy processes")
def test_stdio_proxy_round_trip_and_teardown():
    cmd = [sys.executable, "-I", "-B", str(Path(proxy.__file__).resolve())]
    ar, aw = os.pipe()
    br, bw = os.pipe()
    guest = subprocess.Popen([*cmd, "guest"], stdin=ar, stdout=bw)
    gateway = subprocess.Popen([*cmd, "gateway", "192.0.2.0/24"], stdin=br, stdout=aw)
    for fd in (ar, aw, br, bw):
        os.close(fd)
    try:
        subprocess.run([*cmd, "probe"], check=True, timeout=10)
        assert guest.poll() is gateway.poll() is None
        guest.terminate()
        assert gateway.wait(timeout=5) == 0
    finally:
        for proc in (guest, gateway):
            if proc.poll() is None:
                proc.kill()
            proc.wait()
