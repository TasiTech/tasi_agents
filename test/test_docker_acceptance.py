"""Opt-in checks of the real Docker SDK, sandbox instance, and MCP bridge."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import os
from statistics import median
import tempfile
import time
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from src.agent.runtime.context import agent_run_scope
from src.agent.runtime.models import RuntimeSettings
from src.agent.runtime.policy import clear_grants, decide, pending_approvals
from src.agent.runtime.programmatic import ProgrammaticTool
from src.agent.sandbox import docker_backend, service
from src.agent.sandbox.context import agent_execution
from src.agent.sandbox.models import SandboxSettings
from test.test_agent_runtime import request, runtime, until
from test.test_programmatic_tools import Remote, actor
from test.test_sandbox import sandbox


pytestmark = pytest.mark.skipif(
    os.getenv("TASI_RUN_DOCKER_SANDBOX_TESTS") != "1",
    reason="Requires a local Docker engine and an opted-in sandbox image",
)


def sandbox_settings():
    return SandboxSettings(mode="docker", image=os.getenv("TASI_TEST_SANDBOX_IMAGE", "tasi-sandbox:latest"))


def _demo_wheel(workspace):
    wheel = "acceptance_demo-1.0-py3-none-any.whl"
    with ZipFile(workspace / wheel, "w") as archive:
        archive.writestr("acceptance_demo.py", "VALUE = 42\n")
        metadata = "acceptance_demo-1.0.dist-info/"
        archive.writestr(metadata + "METADATA", "Metadata-Version: 2.1\nName: acceptance-demo\nVersion: 1.0\n")
        archive.writestr(metadata + "WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
        archive.writestr(metadata + "RECORD", "")
    return wheel


def test_image_environment_roundtrip(sandbox):
    runtime, values = sandbox
    original = sandbox_settings()
    values[service.SETTINGS_KEY] = original.model_dump()
    _image_roundtrip(runtime, original)


def _image_roundtrip(runtime, original):
    assert not runtime.images() and not runtime.instances()
    client = docker_backend.client()
    image = client.images.get(original.image)
    try:
        with tempfile.TemporaryFile() as stream:
            for block in image.save(named=False):
                stream.write(block)
            stream.seek(0)
            uploaded, = runtime.load_image(stream)
        assert uploaded["id"] == image.id and uploaded["tags"] == []
        assert runtime.images() == [uploaded]
        runtime.save_settings(original.model_copy(update={"image": image.id}))
        instance = runtime.create_instance("imagecheck")
        assert runtime.instance_action(instance["id"], "stop")["status"] == "exited"
        assert runtime.instance_action(instance["id"], "start")["status"] == "running"
        wheel = _demo_wheel(runtime.workspace("imagecheck"))
        result = runtime.run("imagecheck", ["/bin/sh", "-ec", """
python -m venv .venv
.venv/bin/python -m pip install --no-index --disable-pip-version-check "$1"
mkdir -p node_modules/example deps .home
echo 'installed' > node_modules/example/index.js
echo 'READY = True' > deps/ready.py
echo 'chat-file' > private-report.txt
echo 'workspace-only' > .home/local.txt
echo 'ignored' > deps/.env
""", "setup", wheel])
        assert result["status"] == "completed", result
        saved = runtime.save_instance_image(instance["id"], "sandbox-check:v1")
        assert saved["id"] != uploaded["id"] and saved["source"] == "snapshot"
        assert saved["tags"] == ["sandbox-check:v1"]
        with runtime.export_image(saved["id"]) as (filename, stream):
            assert filename.endswith(".tar")
            runtime.delete_image(saved["id"])
            assert runtime.images() == [uploaded]
            imported, = runtime.load_image(stream)
        assert imported["id"] == saved["id"] and imported["tags"] == ["sandbox-check:v1"]
        direct = client.containers.run(
            imported["id"], entrypoint=["python", "-c"],
            command=["import acceptance_demo, ready; print(acceptance_demo.VALUE, ready.READY)"],
            network_mode="none", user="65534:65534", read_only=True, remove=True,
            cap_drop=["ALL"], security_opt=["no-new-privileges:true"], mem_limit="256m", pids_limit=64,
        )
        assert direct.strip() == b"42 True", direct
        runtime.save_settings(original.model_copy(update={"image": imported["id"]}))
        probe = runtime.run("freshworkspace", ["python", "-c", """
import acceptance_demo, ready
from pathlib import Path
assert Path("node_modules/example/index.js").read_text().strip() == "installed"
assert ready.READY and not list(Path(".").glob("*.whl"))
assert all(not Path(name).exists() for name in ("private-report.txt", ".home/local.txt", "deps/.env"))
print(acceptance_demo.VALUE)
"""])
        assert probe["status"] == "completed" and probe["stdout"].strip() == "42", probe
        restored = next(item for item in runtime.instances() if item["owner_user_id"] == "freshworkspace")
        updated = runtime.save_instance_image(restored["id"], "sandbox-check:v2")
        assert updated["id"] != imported["id"] and updated["tags"] == ["sandbox-check:v2"]
        print("Isolated image upload, instance start/stop, dependency snapshot, export, reimport, fresh workspace and privacy checks passed.")
    finally:
        for instance in runtime.instances():
            if instance["owner_user_id"] in {"imagecheck", "freshworkspace"}:
                runtime.instance_action(instance["id"], "remove")
        # The isolated test fixture may use a custom, preconfigured image tag,
        # which cannot be re-selected via the managed image picker.
        service._db().set(service.SETTINGS_KEY, original.model_dump())
        for entry in runtime.images():
            runtime.delete_image(entry["id"])
        assert client.images.get(original.image).id == image.id
        client.close()


def test_docker_offline_package_install_and_startup(sandbox):
    sandbox_service, values = sandbox
    settings = sandbox_settings()
    values[service.SETTINGS_KEY] = settings.model_dump()
    workspace = sandbox_service.workspace("acceptance")
    wheel = _demo_wheel(workspace)
    try:
        durations = []
        for _ in range(4):
            started = time.monotonic()
            result = sandbox_service.run("acceptance", ["python", "-c", "print('ready')"])
            durations.append(time.monotonic() - started)
            assert result["status"] == "completed", result
        instances = sandbox_service.instances()
        assert len(instances) == 1 and instances[0]["status"] == "exited"
        client = docker_backend.client()
        try:
            image_bytes = client.images.get(settings.image).attrs["Size"]
            instance = client.containers.get(instances[0]["id"])
            assert instance.attrs["HostConfig"]["NetworkMode"] == "none"
            assert instance.attrs["HostConfig"]["ReadonlyRootfs"] is True
            assert {item["Destination"] for item in instance.attrs["Mounts"]} == {"/workspace"}
        finally:
            client.close()
        installed = sandbox_service.run("acceptance", [
            "python", "-m", "pip", "install", "--no-index", "--disable-pip-version-check", "--target", "deps", wheel,
        ])
        assert installed["status"] == "completed", installed
        result = sandbox_service.run("acceptance", [
            "python", "-c", "import sys; sys.path.insert(0, 'deps'); import acceptance_demo; print(acceptance_demo.VALUE)",
        ])
        assert result["status"] == "completed" and result["stdout"].strip() == "42", result
        print(f"image_bytes={image_bytes} first_run_s={durations[0]:.3f} reused_run_median_s={median(durations[1:]):.3f}")
    finally:
        for instance in sandbox_service.instances():
            sandbox_service.instance_action(instance["id"], "remove")


def test_docker_programmatic_mcp_approval_and_cancel(runtime, monkeypatch):
    from src.agent import sandbox as sandbox_package
    from src.common.config import g_config

    monkeypatch.setitem(g_config, "sandbox", sandbox_settings().model_dump())
    values = {}
    db = SimpleNamespace(get=values.get, set=values.__setitem__)
    monkeypatch.setattr(service, "_db", lambda: db)
    sandbox_service = service.SandboxService()
    monkeypatch.setattr(service, "sandbox_service", sandbox_service)
    monkeypatch.setattr(sandbox_package, "sandbox_service", sandbox_service)
    monkeypatch.setattr(sandbox_service, "start_monitor", lambda: None)
    settings = RuntimeSettings(approval_mode="writes", programmatic_tools_enabled=True)
    runtime.store().save_settings(settings)
    row, _ = runtime.store().create(request(), "docker-mcp", settings)
    agent = actor({"_agent_run_id": row["id"]})
    remote = Remote()

    def execute(code):
        with agent_run_scope(agent), agent_execution(agent):
            return asyncio.run(ProgrammaticTool(agent, [remote]).execute(code, ["query"], timeout=45))

    code = "from tasi_tools import call_tool\nprint(call_tool('query', {'value': 2}))"
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            approved = executor.submit(execute, code + "\nopen('receipt.txt', 'w').write('ok')")
            outcome = until(lambda: pending_approvals("alice", "chat") or approved.done(), timeout=20)
            assert isinstance(outcome, list), approved.result()
            review = outcome[0]
            assert not remote.calls
            decide("alice", review["id"], "approve")
            result = approved.result(timeout=20)
            assert result.success and '"value": 4' in result.content and "receipt.txt" in result.content, result

            clear_grants("alice", "chat")
            cancelled = executor.submit(execute, code)
            until(lambda: pending_approvals("alice", "chat"), timeout=20)
            job = list(sandbox_service.jobs.values())[-1]
            sandbox_service.cancel("alice", job.id)
            result = cancelled.result(timeout=20)
            assert not result.success and remote.calls == [{"value": 2}]
            assert not pending_approvals("alice", "chat")
    finally:
        sandbox_service.shutdown()
        for job in sandbox_service.jobs.values():
            job.done.wait(10)
        for instance in sandbox_service.instances():
            sandbox_service.instance_action(instance["id"], "remove")
