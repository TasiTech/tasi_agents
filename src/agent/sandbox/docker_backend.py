"""Docker control plane. The Docker socket is never mounted into sandboxes."""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from pathlib import Path

from . import docker_workspace as mounts
from .docker_workspace import host_workspace, workspace_id
from .models import SandboxSettings

MANAGED = "tasi.sandbox.managed"
OWNER = "tasi.sandbox.owner"
POLICY = "tasi.sandbox.policy"
DEPLOYMENT = "tasi.sandbox.deployment"
USER_MOUNT = "tasi.sandbox.user_mount"
_lock = threading.RLock()


def client():
    try:
        import docker
    except ImportError as exc:
        raise RuntimeError("Docker SDK is missing; install the API dependencies (docker>=7.1,<8)") from exc
    if not hasattr(docker, "from_env"):
        raise RuntimeError("Docker SDK is missing; install docker>=7.1,<8 (the repository docker/ directory is not the SDK)")
    return docker.from_env(timeout=30)


def policy_client():
    try:
        return client()
    except Exception as exc:
        raise ValueError(
            "The API cannot reach Docker. Start the offline package with --docker-sandbox, "
            "or configure access to the Docker engine used by this API."
        ) from exc


def validate_policy_image(image: str):
    api = policy_client()
    try:
        from docker.errors import ImageNotFound

        try:
            api.ping()
            api.images.get(image)
        except ImageNotFound as exc:
            raise ValueError("The selected sandbox image is missing. Upload it or choose another sandbox image.") from exc
        except Exception as exc:
            raise ValueError("Docker is unavailable while checking the selected sandbox image.") from exc
    finally:
        api.close()


def fingerprint(settings: SandboxSettings) -> str:
    return hashlib.sha256(json.dumps(settings.model_dump(), sort_keys=True).encode()).hexdigest()


def deployment_id() -> str:
    from src.agent.tools.workspace_paths import get_workspace_base_path
    base = os.getenv("TASI_SANDBOX_HOST_WORKSPACE_BASE") or str(get_workspace_base_path())
    return hashlib.sha256(base.encode()).hexdigest()[:16]


def container_filter(user_id: str | None = None) -> dict:
    labels = [f"{MANAGED}=1", f"{DEPLOYMENT}={deployment_id()}"]
    if user_id is not None:
        labels.append(f"{OWNER}={user_id}")
    return {"label": labels}


def container_name(user_id: str) -> str:
    return "tasi-sandbox-" + deployment_id() + "-" + mounts.user_key(user_id)


def instance_workspace(container) -> Path:
    from src.agent.tools.workspace_paths import get_workspace_base_path

    owner = container.labels.get(OWNER)
    bindings = [m for m in container.attrs["Mounts"] if m["Destination"] == "/workspace"]
    if not owner or len(bindings) != 1 or bindings[0]["Type"] != "bind":
        raise ValueError("Expected a sandbox owner and workspace mount")
    source = bindings[0]["Source"]
    if container.labels.get(USER_MOUNT) == "1":
        if source != host_workspace(mounts.mount_path(owner)):
            raise ValueError("Unexpected user sandbox mount")
        return mounts.current_workspace(owner)
    # Legacy instances and direct binds still require a matching path and label.
    base = get_workspace_base_path()
    workspace = base / Path(source).relative_to(os.getenv("TASI_SANDBOX_HOST_WORKSPACE_BASE") or base)
    if (mounts.workspace_scope(owner, workspace) != container.labels.get("tasi.sandbox.scope", "user")
            or workspace_id(workspace) != container.labels.get("tasi.sandbox.workspace")):
        raise ValueError("Sandbox workspace is unavailable or has changed")
    return workspace


def info(container) -> dict:
    container.reload()
    attrs = container.attrs
    owner = container.labels.get(OWNER, "")
    key = container.labels.get("tasi.sandbox.workspace", "legacy-user")
    scope = container.labels.get("tasi.sandbox.scope", "user")
    name = container.labels.get("tasi.sandbox.workspace_name", "")
    if container.labels.get(USER_MOUNT) == "1":
        try:
            workspace = instance_workspace(container)
            key, scope = workspace_id(workspace), mounts.workspace_scope(owner, workspace)
            name = mounts.display_name(owner, workspace)
        except (OSError, ValueError):
            # An unavailable workspace must not hide the instance from removal.
            key = scope = name = ""
    return {"id": container.id, "name": container.name, "status": container.status,
            "owner_user_id": owner, "image": attrs.get("Config", {}).get("Image", ""),
            "created_at": attrs.get("Created", ""), "last_used": container.labels.get("tasi.sandbox.created", ""),
            "workspace_id": key, "workspace_scope": scope, "workspace_name": name}


def _initialize(container, workspace, seed, indirect):
    from .environment_image import restore_environment

    try:
        if indirect:
            mounts.verify_mount(container, workspace)
        if seed:
            restore_environment(container, seed)
    except Exception:
        container.remove(force=True)
        raise


def ensure_container(api, user_id: str, workspace: Path, settings: SandboxSettings, context=None, *, workspace_name=None):
    from .environment_image import SEED_LABEL

    name = container_name(user_id)
    scope = mounts.workspace_scope(user_id, workspace)
    if workspace_name is None:
        workspace_name = (context.session_id if scope == "conversation" else context.agent_name if scope == "agent-user"
                          else context.run_id if scope == "temporary" else user_id) if context else user_id
    # Windows Docker Desktop may resolve host links before passing them to the
    # daemon. Replace the single direct-bind instance when its workspace changes.
    indirect = os.name != "nt"
    source = mounts.mount_path(user_id) if indirect else workspace
    with _lock:
        image = api.images.get(settings.image)  # Local images only; never pull during a tool call.
        if image.attrs.get("Os", "linux") != "linux":
            raise ValueError("Sandbox images must be Linux images with /bin/sh and Python")
        seed = (image.attrs.get("Config", {}).get("Labels") or {}).get(SEED_LABEL)
        containers = api.containers.list(all=True, filters=container_filter(user_id))
        existing = next((c for c in containers if c.name == name), None)
        legacy = [c for c in containers if c.name != name]
        for old in legacy:
            old.reload()
            if old.status != "exited":
                raise ValueError("Stop the previous sandbox instance before switching to per-user containers")
            legacy_name = "tasi-sandbox-" + deployment_id() + "-" + workspace_id(instance_workspace(old))
            if (old.name != legacy_name or not old.attrs["HostConfig"]["ReadonlyRootfs"]
                    or old.labels.get(OWNER) != user_id or old.labels.get(DEPLOYMENT) != deployment_id()):
                raise ValueError("Unexpected legacy sandbox instance. Review it before upgrading.")
        if existing:
            existing.reload()
            try:
                previous = instance_workspace(existing)
            except (OSError, ValueError):
                previous = None
            if (existing.labels.get(POLICY) != fingerprint(settings)
                    or existing.labels.get("tasi.sandbox.image_id") != image.id
                    or (existing.labels.get(USER_MOUNT) == "1") != indirect
                    or previous is None or (not indirect and previous != workspace)):
                existing.remove(force=True)
                existing = None
            elif previous != workspace and existing.status == "running":
                existing.stop(timeout=3)
                existing.reload()
        if existing is None or existing.status != "running":
            if indirect:
                mounts.select_workspace(user_id, workspace, workspace_name)
            if existing:
                existing.start()
                _initialize(existing, workspace, seed if previous != workspace else None, indirect)
            else:
                existing = _create(api, image, user_id, name, settings, source,
                                   {USER_MOUNT: "1"} if indirect else {
                                       "tasi.sandbox.workspace": workspace_id(workspace),
                                       "tasi.sandbox.scope": scope, "tasi.sandbox.workspace_name": workspace_name})
                _initialize(existing, workspace, seed, indirect)
        try:
            for old in legacy:
                old.remove()  # Only stopped containers. Bind-mounted files stay in place.
        except Exception:
            existing.stop(timeout=3)
            raise
        return existing


def _create(api, image, user_id, name, settings, source, labels):
    from docker.types import Mount
    uid = os.getuid() if hasattr(os, "getuid") else 1000
    gid = os.getgid() if hasattr(os, "getgid") else 1000
    # A root API process still launches an unprivileged container account.
    identity = f"{uid}:{gid}" if uid else "65534:65534"
    image_path = next((item[5:] for item in image.attrs.get("Config", {}).get("Env", []) if item.startswith("PATH=")),
                      "/usr/local/bin:/usr/bin:/bin")
    return api.containers.run(
        image.id, entrypoint=["/bin/sh", "-c"], command=["trap 'exit 0' TERM INT; while :; do sleep 3600 & wait $!; done"],
        name=name, detach=True, init=True, user=identity, working_dir="/workspace",
        mounts=[Mount(target="/workspace", source=host_workspace(source), type="bind")],
        read_only=True, tmpfs={"/tmp": "rw,nosuid,nodev,size=128m,mode=1777"},
        cap_drop=["ALL"], security_opt=["no-new-privileges:true"],
        network_mode="bridge" if settings.network_enabled else "none",
        mem_limit=f"{settings.memory_mb}m", memswap_limit=f"{settings.memory_mb}m",
        nano_cpus=int(settings.cpu_limit * 1_000_000_000), pids_limit=settings.pids_limit,
        environment={"HOME": "/workspace/.home", "TMPDIR": "/tmp", "PYTHONUNBUFFERED": "1",
                     "PATH": "/workspace/.venv/bin:/workspace/node_modules/.bin:" + image_path,
                     "PIP_CACHE_DIR": "/workspace/.home/.cache/pip", "UV_CACHE_DIR": "/workspace/.home/.cache/uv",
                     "npm_config_cache": "/workspace/.home/.cache/npm"},
        labels={MANAGED: "1", OWNER: user_id, POLICY: fingerprint(settings), "tasi.sandbox.image_id": image.id,
                **labels,
                DEPLOYMENT: deployment_id(), "tasi.sandbox.created": str(time.time())},
    )


def managed_container(api, container_id: str):
    container = api.containers.get(container_id)
    if container.labels.get(MANAGED) != "1" or container.labels.get(DEPLOYMENT) != deployment_id():
        raise ValueError("Only TASI sandbox containers can be managed")
    return container
