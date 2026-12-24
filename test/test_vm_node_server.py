"""Exercise node admission and forwarding with in-memory streams and a fake KVM."""
import asyncio
import threading

import pytest

from src.agent.vm.node import VMNode
from src.agent.vm.resources import DEFAULT_RESOURCES
from src.agent.vm.server import NodeServer
from src.agent.vm.wire import decode, encode
from test.test_vm_node import FakeKVM


SIZE = {"vcpus": 4, "memory_mib": 8192, "data_gib": 15}
RUN = {"user_id": "u", "session_id": "s", "run_id": "r"}
ARCHIVE = "a" * 64
IMAGE = "sha256:" + "b" * 64


class Sink:
    def __init__(self):
        self.rows = []

    def write(self, frame):
        self.rows.append(decode(frame))

    async def drain(self):
        pass

    def close(self):
        pass


@pytest.fixture
def exchange(tmp_path):
    node = VMNode(tmp_path, FakeKVM(), resource_caps=SIZE)

    def submit(first, runtimes=None, *, image_handler=None, resolver=None, isolation=None, docker_caps=None):
        client, guest = Sink(), Sink()
        if docker_caps is not None:
            node.backend.docker_capabilities = docker_caps
        if resolver:
            node.backend.resolve_image = resolver

        async def connect(lease):
            assert node.heartbeat(lease)
            expected = IMAGE if "archive_id" in first else None
            assert node.machine_for_lease(lease).image == expected
            stream = asyncio.StreamReader()
            stream.feed_data(encode({"type": "done"}) + encode({"type": "released"}))
            return stream, guest

        async def send():
            server = NodeServer(node, 2, {"max_sessions": 2}, connect, runtimes=runtimes, image_handler=image_handler,
                                isolation_ready=isolation)
            stream = asyncio.StreamReader()
            stream.feed_data(encode(first))
            try:
                await asyncio.wait_for(server.handle(stream, client), 3)
            finally:
                server.admission.shutdown()

        asyncio.run(send())
        return [row for row in client.rows if row["type"] != "tick"], guest.rows, node.instances()

    yield submit
    node.close()


def test_only_the_controller_consumes_docker_policy(exchange):
    defaults = {"user":"root","network":True,"gpu_count":0}
    caps = {"network":True,"gpu_count":0,"defaults":defaults}
    policy = dict(defaults,user="agent",network=False)
    req = dict(RUN, type="run_docker", archive_id=ARCHIVE, docker=policy)
    response, frames, _ = exchange(req)
    assert response == [{"type":"error","code":"runtime"}] and not frames
    bad = dict(req,docker=dict(policy,gpu_count=1))
    response, frames, _ = exchange(bad, docker_caps=caps)
    assert response == [{"type":"error","code":"resources"}] and not frames
    response, frames, instances = exchange(req, ["docker"], image_handler=object(), resolver=lambda _:IMAGE)
    assert frames == [dict(RUN, type="run")]
    assert instances[0]["docker"] == policy
    assert response[-1]["type"] == "released"


def test_kata_unavailable_keeps_status_but_blocks_all_execution(exchange):
    status, _, _ = exchange({"type": "instances"}, isolation=False)
    assert status[0]["result"]["isolation_ready"] is False
    assert exchange({"type": "isolation"}, isolation=False)[0] == [{"type": "result", "result": False}]
    for operation in ("run", "run_native", "run_sized", "run_image", "prepare_image"):
        response, frames, instances = exchange({**RUN, "type": operation}, isolation=False)
        assert response == [{"type": "error", "code": "unavailable"}]
        assert not frames and not instances
    assert exchange({"type": "isolation"}, isolation=True)[0] == [{"type": "result", "result": True}]


@pytest.mark.parametrize("runtimes", [None, ["native"], ["docker", "native"]])
def test_instance_report_exposes_defaults_and_caps_separately(exchange, runtimes):
    response, frames, _ = exchange({"type": "instances"}, runtimes)
    assert response == [{"type": "result", "result": {
        "limits": {**DEFAULT_RESOURCES, "max_sessions": 2}, "resource_caps": SIZE,
        "runtimes": runtimes or ["docker"], "instances": [],
    }}]
    assert not frames


@pytest.mark.parametrize("request_fields,guest_type,runtimes", [
    ({"type": "run"}, "run", None),
    ({"type": "run_sized", "resources": SIZE}, "run", ["docker"]),
    ({"type": "run_native"}, "run_native", ["native"]),
    ({"type": "run_native", "resources": SIZE}, "run_native", ["docker", "native"]),
])
def test_sizing_is_applied_only_by_node(exchange, request_fields, guest_type, runtimes):
    response, frames, instances = exchange({**RUN, **request_fields}, runtimes)
    assert response == [{"type": "done"}, {"type": "released"}]
    assert frames == [{**RUN, "type": guest_type}]
    assert instances[0]["resources"] == request_fields.get("resources", DEFAULT_RESOURCES)
    assert not instances[0]["sessions"]


@pytest.mark.parametrize("request_fields,runtimes,code", [
    ({"type": "run_native"}, None, "runtime"),
    ({"type": "run"}, ["native"], "runtime"),
    ({"type": "run_sized", "resources": SIZE}, ["native"], "runtime"),
    ({"type": "run", "resources": SIZE}, None, "resources"),
    ({"type": "run_sized"}, None, "resources"),
    ({"type": "run_sized", "resources": {**SIZE, "vcpus": 5}}, None, "resources"),
    ({"type": "run_native", "resources": None}, ["native"], "resources"),
    ({"type": "run_native", "resources": {**SIZE, "vcpus": True}}, ["native"], "resources"),
    ({"type": "run_native", "resources": {**SIZE, "data_gib": 16}}, ["native"], "resources"),
])
def test_rejection_precedes_vm_and_guest_contact(exchange, request_fields, runtimes, code):
    response, frames, instances = exchange({**RUN, **request_fields}, runtimes)
    assert response == [{"type": "error", "code": code}]
    assert not frames and not instances


@pytest.mark.parametrize("runtimes", [[], "docker", ["docker", "docker"], ["unknown"], [True]])
def test_invalid_runtime_allowlist_rejected(runtimes):
    with pytest.raises(ValueError):
        NodeServer(None, 1, {}, runtimes=runtimes)


def test_image_prepare_is_dispatched_only_to_the_controller(exchange):
    first = {"type": "prepare_image", "archive_id": ARCHIVE, "size": 128}
    calls = []

    async def handle(payload, reader, writer):
        calls.append(payload)
        writer.write(encode({"type": "ready", "archive_id": payload["archive_id"]}))
        await writer.drain()

    assert exchange(first) == ([{"type": "error", "code": "image"}], [], [])
    assert exchange(first, ["native"], image_handler=handle) == ([{"type": "error", "code": "image"}], [], [])
    assert not calls
    assert exchange(first, image_handler=handle) == ([{"type": "ready", "archive_id": ARCHIVE}], [], [])
    assert calls == [first]


@pytest.mark.parametrize("options", [{}, {"resources": SIZE}])
def test_run_image_resolves_off_loop_and_never_forwards_image_controls(exchange, options):
    owner = threading.get_ident()
    looked_up = []

    def lookup(archive):
        assert threading.get_ident() != owner
        looked_up.append(archive)
        return IMAGE

    first = {**RUN, "type": "run_image", "archive_id": ARCHIVE, "images": ["chat-photo"], **options}
    response, frames, instances = exchange(first, image_handler=object(), resolver=lookup)
    assert looked_up == [ARCHIVE]
    assert response == [{"type": "done"}, {"type": "released"}]
    assert frames == [{**RUN, "type": "run", "images": ["chat-photo"]}]
    assert instances[0]["resources"] == options.get("resources", DEFAULT_RESOURCES)


@pytest.mark.parametrize("fields", [
    {"type": "run_image"}, {"type": "run_image", "archive_id": "A" * 64},
    {"type": "run_image", "archive_id": IMAGE}, {"type": "run_image", "archive_id": 1},
    {"type": "run_image", "archive_id": ARCHIVE, "image_id": IMAGE},
    {"type": "run", "image": IMAGE}, {"type": "run", "archive_id": ARCHIVE},
    {"type": "run_sized", "archive_id": ARCHIVE, "resources": SIZE},
    {"type": "run_native", "archive_id": ARCHIVE}, {"type": "run", "image_tag": "example:latest"},
])
def test_raw_or_malformed_image_fields_rejected_before_resolution(exchange, fields):
    def unexpected(_):
        pytest.fail("unexpected resolution")

    first = {**RUN, **fields}
    assert exchange(first, image_handler=object(), resolver=unexpected) == ([{"type": "error", "code": "image"}], [], [])


def test_run_image_requires_capable_controller_and_validated_local_mapping(exchange):
    first = {**RUN, "type": "run_image", "archive_id": ARCHIVE}
    denied = ([{"type": "error", "code": "image"}], [], [])
    assert exchange(first, resolver=lambda _: IMAGE) == denied
    assert exchange(first, ["native"], image_handler=object(), resolver=lambda _: IMAGE) == denied

    def missing(_):
        raise RuntimeError("private controller detail")

    assert exchange(first, image_handler=object(), resolver=missing) == denied
    for value in (None, "unapproved:tag", "sha256:abc", "sha256:" + "B" * 64, ARCHIVE, 42):
        assert exchange(first, image_handler=object(), resolver=lambda _: value) == denied
