"""Concurrency and recovery tests. No virtualization, guest, or network access."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
import time

import pytest

from src.agent.vm.node import NodeError, NodeLimits, VMNode
from src.agent.vm.resources import DEFAULT_RESOURCES, validate_resources


class FakeKVM:
    def __init__(self):
        self.live = {}
        self.started = []
        self.block_start = Event()
        self.block_start.set()
        self.uncertain = False
        self.fail_start = False

    def verify_inventory(self, known):
        assert set(self.live.values()).issubset(known)

    def start(self, machine):
        assert machine.vm_id not in self.live
        self.live[machine.vm_id] = machine
        self.started.append(machine)
        assert self.block_start.wait(5)
        if self.fail_start:
            raise RuntimeError("boot was interrupted after creation")

    def running(self, machine):
        return self.live.get(machine.vm_id) == machine

    def stop(self, machine):
        if self.uncertain:
            raise RuntimeError("no reliable shutdown result")
        if machine.vm_id in self.live:
            assert self.live.pop(machine.vm_id) == machine


def wait_for(condition):
    end = time.monotonic() + 4
    while not condition():
        assert time.monotonic() < end
        time.sleep(0.01)


@pytest.fixture
def pool(tmp_path):
    created = []
    now = [1000]

    def factory(backend=None, resource_caps=None, **limits):
        node = VMNode(tmp_path, backend or FakeKVM(), NodeLimits(**limits),
                      resource_caps=resource_caps, clock=lambda: now[0])
        node.now = now
        created.append(node)
        return node

    yield factory
    for node in created:
        node.close()


def test_docker_policy_gpu_leases_and_drain(pool):
    backend = FakeKVM()
    backend.gpu_groups = (3, 17)
    gpu = {"gpu_count": 1, "network": True, "user": "agent"}
    backend.docker_capabilities = {"defaults":gpu, "network":True, "gpu_count":2}
    node = pool(backend)
    with pytest.raises(NodeError, match="resources"):
        node.acquire("bad","s","invalid",docker={**gpu, "gpu_count":3})
    first = node.acquire("a","s1","1",docker=gpu)
    other = node.acquire("b","s2","2",docker=gpu)
    assert node.machine_for_lease(first).gpu_groups == (3,)
    assert node.machine_for_lease(other).gpu_groups == (17,)
    with ThreadPoolExecutor(2) as workers:
        pending = workers.submit(node.acquire, "c","s3","3",docker=gpu)
        wait_for(lambda: any(v["pending"] for v in node.instances()))
        assert not pending.done()
        node.release(other)
        third = pending.result(5)
        assert node.machine_for_lease(third).gpu_groups == (17,)
        offline = dict(user="root", network=False, gpu_count=0)
        change = workers.submit(node.acquire, "a","s4","4",docker=offline)
        wait_for(lambda: any(v["pending"] for v in node.instances()))
        assert not change.done()
        node.release(first)
        next_lease = change.result(5)
        assert next_lease.generation > first.generation
        updated = node.machine_for_lease(next_lease)
        assert updated.docker == offline and not updated.gpu_groups
        node.release(next_lease)
        node.release(third)


def test_same_user_boot_once_cancel_one_then_admit_third(pool):
    node = pool()
    kvm = node.backend
    kvm.block_start.clear()
    with ThreadPoolExecutor(3) as workers:
        first = workers.submit(node.acquire, "u", "A", "a")
        wait_for(lambda: kvm.started)
        second = workers.submit(node.acquire, "u", "B", "b")
        wait_for(lambda: node.instances()[0]["pending"] == 2)
        third = workers.submit(node.acquire, "u", "C", "c")
        wait_for(lambda: node.instances()[0]["pending"] == 3)
        kvm.block_start.set()
        a, b = first.result(4), second.result(4)
        assert a.vm_id == b.vm_id and a.cid == b.cid and len(kvm.started) == 1
        assert node.instances()[0]["active_sessions"] == 2
        assert not node.cancel("another-user", "a")
        assert node.cancel("u", "a")
        assert not node.heartbeat(a) and node.heartbeat(b)
        assert not third.done() and node.instances()[0]["pending"] == 1
        assert node.release(a)
        c = third.result(4)
        assert node.heartbeat(b) and c.cid == b.cid
        assert not node.disconnect(a) and not node.release(a)
        assert node.release(c) and node.release(b)
    assert len(kvm.live) == 1


def test_session_mutex_limits_queue_timeout_and_queued_cancel(pool):
    node = pool(max_sessions=1, max_pending=1, queue_timeout=3)
    a = node.acquire("u", "A", "a")
    with pytest.raises(NodeError, match="conflict"):
        node.acquire("u", "A", "different")
    with pytest.raises(NodeError, match="conflict"):
        node.acquire("other", "B", "a")
    with ThreadPoolExecutor(1) as worker:
        queued = worker.submit(node.acquire, "u", "B", "b")
        wait_for(lambda: node.instances()[0]["pending"])
        with pytest.raises(NodeError, match="queue_full"):
            node.acquire("u", "C", "c")
        node.now[0] += 4
        node.reap()
        with pytest.raises(NodeError, match="timeout"):
            queued.result(3)
        queued = worker.submit(node.acquire, "u", "C", "c")
        wait_for(lambda: node.instances()[0]["pending"])
        assert node.cancel("u", "c")
        with pytest.raises(NodeError, match="cancelled"):
            queued.result(3)
    with pytest.raises(NodeError, match="cancelled"):
        node.acquire("u", "D", "d", lambda: True)
    assert node.heartbeat(a)


def test_isolation_during_slow_start_and_stale_lease_rejection(pool):
    node = pool()
    a = node.acquire("alice", "A", "a")
    node.backend.block_start.clear()
    with ThreadPoolExecutor(1) as worker:
        b = worker.submit(node.acquire, "bob", "A", "b")
        wait_for(lambda: len(node.backend.started) == 2)
        assert node.heartbeat(a)
        node.backend.block_start.set()
        b = b.result(3)
    assert a.cid != b.cid and a.vm_id != b.vm_id
    assert not node.heartbeat(replace(a, generation=999))
    assert not node.release(replace(a, user_id="bob"))
    assert not node.disconnect(replace(a, cid=b.cid))
    assert node.disconnect(a) and node.heartbeat(b)
    new = node.acquire("alice", "A", "c")
    assert new.vm_id == a.vm_id and new.generation > a.generation and new.cid != a.cid
    assert not node.release(a) and not node.disconnect(a)


def test_lease_expiry_and_cancellation_escalate_only_after_grace(pool):
    node = pool(lease_seconds=10, run_seconds=16, cancel_grace=10)
    a = node.acquire("user", "A", "a")
    b = node.acquire("user", "B", "b")
    node.now[0] += 9
    assert node.heartbeat(b)
    node.now[0] += 2
    assert not node.heartbeat(a)
    assert node.release(a) and node.heartbeat(b)
    node.now[0] += 6
    assert not node.heartbeat(b)
    node.reap()
    assert node.backend.live
    node.now[0] += 11
    node.reap()
    assert not node.backend.live and not node.heartbeat(b)


def test_quarantine_on_lost_contact_never_starts_a_second_vm(pool):
    node = pool()
    lease = node.acquire("user", "A", "1")
    node.backend.uncertain = True
    assert not node.disconnect(lease)
    assert not node.heartbeat(lease)
    assert node.instances()[0]["status"] == "quarantined"
    with pytest.raises(NodeError, match="unavailable"):
        node.acquire("user", "B", "2")
    assert len(node.backend.started) == 1
    node.backend.uncertain = False
    node.reap()
    assert node.acquire("user", "B", "3").generation == lease.generation + 1


def test_boot_failure_reconciles_partial_domain(pool):
    node = pool()
    node.backend.fail_start = True
    with pytest.raises(NodeError, match="unavailable"):
        node.acquire("u", "s", "failed")
    assert node.instances()[0]["status"] == "stopped"
    assert not node.backend.live
    node.backend.fail_start = False
    assert node.acquire("u", "s", "retry").generation == 2


def test_warm_eviction_and_idle_reclaim(pool):
    node = pool(max_vms=1, idle_seconds=15)
    a = node.acquire("A", "1", "a")
    with pytest.raises(NodeError, match="conflict"):
        node.stop("A")
    node.release(a)
    b = node.acquire("B", "1", "b")
    assert b.vm_id != a.vm_id and list(node.backend.live) == [b.vm_id]
    node.release(b)
    node.now[0] += 14
    node.reap()
    assert node.backend.live
    node.now[0] += 1
    node.reap()
    assert not node.backend.live
    assert node.stop("B")


def test_exclusive_scheduler_restart_recovers_stale_guest(pool):
    node = pool()
    old = node.acquire("user", "s", "sent")
    with pytest.raises(NodeError, match="conflict"):
        pool(node.backend)
    with ThreadPoolExecutor(1) as worker:
        # Simulate lost service with an unconfirmed guest stop and a pending request.
        node.backend.uncertain = True
        node.close()
        assert node.backend.live
        node.backend.uncertain = False
        restarted = pool(node.backend)
        assert not restarted.backend.live
        with pytest.raises(NodeError, match="conflict"):
            restarted.acquire("user", "s", "sent")
        new = worker.submit(restarted.acquire, "user", "s", "new").result(3)
        assert new.vm_id == old.vm_id and new.generation == old.generation + 1
        assert not restarted.heartbeat(old)


def test_pending_queue_reattaches_only_identical_request(pool):
    node = pool(max_sessions=1)
    node.acquire("u", "one", "active")
    with ThreadPoolExecutor(1) as worker:
        pending = worker.submit(node.acquire, "u", "two", "queued")
        wait_for(lambda: node.instances()[0]["pending"])
        node.close()
        with pytest.raises(NodeError, match="closed"):
            pending.result(3)
    restarted = pool(node.backend)
    assert restarted.instances()[0]["pending"] == 1
    with pytest.raises(NodeError, match="conflict"):
        restarted.acquire("other", "two", "queued")
    assert restarted.acquire("u", "two", "queued").generation == 2


def test_oldest_waiting_user_gets_evicted_slot_first(pool):
    node = pool(max_vms=1, max_sessions=1)
    active = node.acquire("alice", "1", "r1")
    with ThreadPoolExecutor(2) as workers:
        bob = workers.submit(node.acquire, "bob", "1", "r2")
        wait_for(lambda: len(node.instances()) == 2)
        alice = workers.submit(node.acquire, "alice", "2", "r3")
        wait_for(lambda: sum(vm["pending"] for vm in node.instances()) == 2)
        node.release(active)
        lease = bob.result(3)
        assert not alice.done()
        node.release(lease)
        assert alice.result(3).generation == 2


def test_disappeared_guest_cannot_hold_a_slot(pool):
    node = pool()
    active = node.acquire("user", "a", "1")
    node.backend.live.clear()
    node.reap()
    assert not node.heartbeat(active)
    replacement = node.acquire("user", "a", "2")
    assert replacement.generation > active.generation
    node.release(replacement)
    node.backend.live.clear()
    with pytest.raises(NodeError, match="unavailable"):
        node.acquire("user", "a", "3")
    assert node.instances()[0]["status"] == "stopped"


@pytest.mark.parametrize("bad", [
    {}, [], None, {**DEFAULT_RESOURCES, "other": 1}, {"vcpus": 1, "memory_mib": 512},
    *({**DEFAULT_RESOURCES, "vcpus": n} for n in (True, False, 0, 1.0, 65, "1")),
    *({**DEFAULT_RESOURCES, "memory_mib": n} for n in (511, 262145)),
    *({**DEFAULT_RESOURCES, "data_gib": n} for n in (0, 2049)),
])
def test_strict_vm_size_contract(bad):
    with pytest.raises(ValueError):
        validate_resources(bad)


def test_caps_default_to_host_and_are_checked_before_queueing(pool):
    minimum = {"vcpus": 1, "memory_mib": 512, "data_gib": 1}
    maximum = {"vcpus": 64, "memory_mib": 262144, "data_gib": 2048}
    assert validate_resources(minimum) == minimum and validate_resources(maximum) == maximum
    with pytest.raises(ValueError):
        pool(resource_caps=minimum)
    host = FakeKVM()
    host.resources = minimum.copy()
    node = pool(host)
    assert node.resource_caps == node.resources == minimum
    for key in minimum:
        with pytest.raises(NodeError, match="resources"):
            node.acquire("u", "s", "rejected", resources={**minimum, key: minimum[key] + 1})
    assert not node.instances() and not host.started
    lease = node.acquire("u", "s", "default")
    assert node.instances()[0]["resources"] == minimum
    assert node.release(lease)


def test_sizing_drains_sessions_once_and_preserves_disk_across_restart(pool):
    larger = {"vcpus": 4, "memory_mib": 8192, "data_gib": 20}
    node = pool(resource_caps=larger)
    one = node.acquire("u", "1", "a")
    two = node.acquire("u", "2", "b", resources={**DEFAULT_RESOURCES, "data_gib": 20})
    assert one.cid == two.cid
    with ThreadPoolExecutor(2) as workers:
        three = workers.submit(node.acquire, "u", "3", "c", resources=larger)
        wait_for(lambda: node.instances()[0]["pending"] == 1)
        four = workers.submit(node.acquire, "u", "4", "d", resources=larger)
        wait_for(lambda: node.instances()[0]["pending"] == 2)
        assert node.release(one)
        assert node.heartbeat(two) and node.instances()[0]["resources"] == DEFAULT_RESOURCES
        assert len(node.backend.started) == 1 and not three.done() and not four.done()
        assert node.release(two)
        c, d = three.result(3), four.result(3)
    assert c.cid == d.cid != one.cid and c.vm_id == one.vm_id and c.generation == 2
    assert node.instances()[0]["resources"] == {**larger, "data_gib": 10}
    assert len(node.backend.started) == 2
    assert node.release(c) and node.release(d)
    node.close()
    restarted = pool(node.backend)
    lease = restarted.acquire("u", "1", "e", resources={**DEFAULT_RESOURCES, "data_gib": 1})
    assert lease.vm_id == one.vm_id and restarted.instances()[0]["resources"] == DEFAULT_RESOURCES


def test_sized_queue_reconnect_requires_unchanged_request(pool):
    small = {"vcpus": 1, "memory_mib": 512, "data_gib": 1}
    node = pool()
    node.acquire("u", "1", "a")
    with ThreadPoolExecutor(1) as worker:
        pending = worker.submit(node.acquire, "u", "2", "b", resources=small)
        wait_for(lambda: node.instances()[0]["pending"] == 1)
        node.close()
        with pytest.raises(NodeError, match="closed"):
            pending.result(3)
    restarted = pool(node.backend)
    with pytest.raises(NodeError, match="conflict"):
        restarted.acquire("u", "2", "b")
    assert restarted.acquire("u", "2", "b", resources=dict(reversed(small.items()))).generation == 2


def test_cancel_pending_resize_never_restarts_active_vm_or_changes_other_users(pool):
    node = pool(max_sessions=3)
    current = node.acquire("alice", "a", "1")
    small = {**DEFAULT_RESOURCES, "memory_mib": 1024, "data_gib": 2}
    with ThreadPoolExecutor(1) as worker:
        pending = worker.submit(node.acquire, "alice", "b", "2", resources=small)
        wait_for(lambda: node.instances()[0]["pending"] == 1)
        assert node.cancel("alice", "2")
        with pytest.raises(NodeError, match="cancelled"):
            pending.result(3)
    other = node.acquire("bob", "a", "3", resources=small)
    assert node.heartbeat(current) and node.heartbeat(other)
    assert current.cid == node.acquire("alice", "c", "4").cid
    assert {vm["user_id"]: vm["resources"] for vm in node.instances()} == {
        "alice": DEFAULT_RESOURCES, "bob": small,
    }


def test_images_require_docker_backend_and_immutable_id(pool):
    node = pool()
    with pytest.raises(NodeError, match="image"):
        node.acquire("u", "s", "VM", image="sha256:" + "a" * 64)
    node.backend.resolve_image = lambda _: None
    for invalid in ("", "registry/worker:latest", "sha256:123", "A" * 64, "sha256:" + "B" * 64, 1):
        with pytest.raises(NodeError, match="image"):
            node.acquire("u", "s", "bad", image=invalid)
    assert node.instances() == []


def test_image_change_queues_until_all_prior_sessions_finish(pool):
    node = pool(max_sessions=3)
    first, second = ("sha256:" + ch * 64 for ch in "ab")
    node.backend.resolve_image = lambda _: first
    a = node.acquire("alice", "one", "a", image=first)
    b = node.acquire("alice", "two", "b", image=first)
    assert a.cid == b.cid and node.machine_for_lease(a).image == first
    with ThreadPoolExecutor(2) as workers:
        change = workers.submit(node.acquire, "alice", "three", "c", image=second)
        wait_for(lambda: node.instances()[0]["pending"] == 1)
        follow = workers.submit(node.acquire, "alice", "four", "d", image=second)
        wait_for(lambda: node.instances()[0]["pending"] == 2)
        assert node.release(a) and node.heartbeat(b)
        assert len(node.backend.started) == 1 and not change.done() and not follow.done()
        assert node.release(b)
        c, d = change.result(3), follow.result(3)
    assert c.cid == d.cid != a.cid and c.vm_id == a.vm_id and c.generation == 2
    assert node.machine_for_lease(c).image == second and len(node.backend.started) == 2
    assert node.release(c) and node.release(d)
    default = node.acquire("alice", "three", "e")
    assert default.generation == 3 and node.machine_for_lease(default).image is None


def test_restart_never_substitutes_image_of_queued_job(pool):
    node = pool()
    image = "sha256:" + "f" * 64
    node.backend.resolve_image = lambda _: image
    current = node.acquire("u", "s1", "a", image=image)
    other = "sha256:" + "d" * 64
    with ThreadPoolExecutor(1) as worker:
        pending = worker.submit(node.acquire, "u", "s2", "b", image=other)
        wait_for(lambda: node.instances()[0]["pending"] == 1)
        node.close()
        with pytest.raises(NodeError, match="closed"):
            pending.result(3)
    restarted = pool(node.backend)
    for mismatch in (None, image):
        with pytest.raises(NodeError, match="conflict"):
            restarted.acquire("u", "s2", "b", image=mismatch)
    resumed = restarted.acquire("u", "s2", "b", image=other)
    assert resumed.vm_id == current.vm_id and resumed.generation == 2
    assert restarted.machine_for_lease(resumed).image == other
