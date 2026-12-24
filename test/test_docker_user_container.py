"""Opt-in acceptance test for a reusable Docker container and isolated chat workspaces."""
import os

import pytest

from src.agent.sandbox import service
from src.agent.sandbox.models import SandboxSettings
from test.test_sandbox import sandbox


@pytest.mark.skipif(
    os.getenv("TASI_RUN_DOCKER_SANDBOX_TESTS") != "1",
    reason="Requires an isolated Docker sandbox deployment and a prebuilt image",
)
def test_reuse_user_container_across_conversations(sandbox):
    runtime, values = sandbox
    settings = SandboxSettings(mode="docker", workspace_scope="conversation",
                               image=os.getenv("TASI_TEST_SANDBOX_IMAGE", "tasi-sandbox:latest"))
    values[service.SETTINGS_KEY] = settings.model_dump()
    _user_container_roundtrip(runtime, settings)


def _user_container_roundtrip(runtime, settings):
    import os
    import tempfile
    import uuid
    from contextlib import closing
    from types import SimpleNamespace

    from src.agent.sandbox import docker_backend
    from src.agent.sandbox.context import agent_execution

    assert os.getenv("TASI_RUN_DOCKER_SANDBOX_TESTS") == "1"
    assert settings.mode == "docker" and settings.workspace_scope == "conversation"
    suffix = uuid.uuid4().hex[:12]
    alice, bob = f"reuse-alice-{suffix}", f"reuse-bob-{suffix}"
    # deps and .home do not participate in chat artifact restoration. A return
    # visit must actually recover the previous workspace to pass these checks.
    command = """
import sys
from pathlib import Path

owner, action = sys.argv[1:]
root = Path("/workspace")
assert Path.cwd() == root
note = root / "private-note.txt"
hidden = root / ".home" / "private-note.txt"
dependency = root / "deps" / f"workspace_check_{owner}.py"
if action == "create":
    assert not list(root.rglob("private-note.txt"))
    assert not list(root.rglob("workspace_check_*.py"))
    note.write_text(owner)
    hidden.write_text(owner)
    dependency.parent.mkdir(exist_ok=True)
    dependency.write_text(f"VALUE = {owner!r}")
assert note.read_text() == hidden.read_text() == owner
assert set(root.rglob("private-note.txt")) == {note, hidden}
assert list(root.rglob("workspace_check_*.py")) == [dependency]
assert dependency.read_text() == f"VALUE = {owner!r}"
print(owner)
"""

    def visit(user_id, session_id, marker, action):
        agent = SimpleNamespace(user_id=user_id, session_id=session_id, name="workspace-check", args={})
        with agent_execution(agent):
            result = runtime.run(user_id, ["python", "-c", command, marker, action])
        assert result["status"] == "completed" and result["stdout"].strip() == marker, result
        own, = [row for row in runtime.instances() if row["owner_user_id"] == user_id]
        assert own["status"] == "exited", own
        return own["id"]

    saved = uploaded = None
    with closing(docker_backend.client()) as client:
        try:
            # A custom opt-in base image needs explicit upload before snapshotting.
            if settings.image != "tasi-sandbox:latest":
                base = client.images.get(settings.image)
                if not any(image["id"] == base.id for image in runtime.images()):
                    with tempfile.TemporaryFile() as stream:
                        for chunk in base.save(named=False):
                            stream.write(chunk)
                        stream.seek(0)
                        uploaded, = runtime.load_image(stream)

            first = visit(alice, "chat-a", "alpha", "create")
            assert visit(alice, "chat-b", "beta", "create") == first
            other = visit(bob, "chat-a", "bob", "create")
            assert other != first
            assert visit(alice, "chat-a", "alpha", "check") == first
            assert visit(alice, "chat-b", "beta", "check") == first
            assert visit(bob, "chat-a", "bob", "check") == other
            assert runtime.create_instance(alice)["id"] == first
            assert runtime.create_instance(alice)["id"] == first
            assert runtime.instance_action(first, "stop")["status"] == "exited"
            assert visit(alice, "chat-a", "alpha", "check") == first
            saved = runtime.save_instance_image(first, f"workspace-check:{suffix}")
            output = client.containers.run(
                saved["id"], entrypoint=["python", "-c"], command=["""
from pathlib import Path
import workspace_check_alpha

assert not list(Path("/workspace").rglob("private-note.txt"))
assert {p.name for p in Path("/workspace/deps").glob("workspace_check_*.py")} == {"workspace_check_alpha.py"}
print(workspace_check_alpha.VALUE)
"""],
                network_mode="none", user="65534:65534", read_only=True, remove=True,
                cap_drop=["ALL"], security_opt=["no-new-privileges:true"], mem_limit="256m", pids_limit=64,
            )
            assert output.strip() == b"alpha", output
            print("Verified container reuse, per-chat files, separate users, admin creation and scoped image saving.")
        finally:
            for instance in runtime.instances():
                if instance["owner_user_id"] in {alice, bob}:
                    runtime.instance_action(instance["id"], "remove")
            for image in (saved, uploaded):
                if image is not None:
                    runtime.delete_image(image["id"])
