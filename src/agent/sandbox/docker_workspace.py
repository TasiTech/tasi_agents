"""Keep one Docker bind source per user, exposing only the active workspace."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import uuid


def user_key(user_id: str) -> str:
    return hashlib.sha256(user_id.encode()).hexdigest()[:24]


def workspace_id(workspace: Path) -> str:
    return hashlib.sha256(str(workspace.resolve()).encode()).hexdigest()[:24]


def host_workspace(workspace: Path) -> str:
    from src.agent.tools.workspace_paths import get_workspace_base_path

    host = os.getenv("TASI_SANDBOX_HOST_WORKSPACE_BASE")
    if not host:
        return str(workspace)
    # Preserve the bind source itself. The daemon resolves its current target
    # when starting the stopped container, including after an API restart.
    return str(Path(host) / workspace.relative_to(get_workspace_base_path()))


def mount_path(user_id: str) -> Path:
    from src.agent.tools.workspace_paths import get_workspace_base_path

    directory = get_workspace_base_path() / ".sandbox-control"
    if directory.is_symlink() or directory.is_junction():
        raise ValueError("Sandbox control storage cannot be a link")
    return directory / ("docker-" + user_key(user_id))


def workspace_scope(user_id: str, workspace: Path) -> str:
    from src.agent.tools.workspace_paths import get_workspace_base_path, normalize_user_id

    owner = normalize_user_id(user_id)
    parts = workspace.relative_to(get_workspace_base_path()).parts
    if not user_id or not workspace.is_dir() or workspace.resolve() != workspace:
        raise ValueError("Sandbox workspace is unavailable or has changed")
    if parts == (owner, "sandbox-workspace"):
        return "user"
    if (len(parts) == 4 and parts[:2] == (owner, "sandbox-workspaces")
            and parts[2] in {"conversation", "agent-user", "temporary"}
            and re.fullmatch("[a-f0-9]{64}", parts[3])):
        return parts[2]
    raise ValueError("Sandbox workspace does not belong to this user")


def current_workspace(user_id: str) -> Path:
    link = mount_path(user_id)
    if not link.is_symlink():
        raise ValueError("No active sandbox workspace")
    workspace = Path(os.path.abspath(link.parent / link.readlink()))
    workspace_scope(user_id, workspace)
    if link.readlink() != Path(os.path.relpath(workspace, link.parent)):
        raise ValueError("Unexpected sandbox mount target")
    return workspace


def select_workspace(user_id: str, workspace: Path, name: str):
    """Called under the user's queue lease and only with the container stopped."""
    workspace_scope(user_id, workspace)
    link = mount_path(user_id)
    link.parent.mkdir(mode=0o700, exist_ok=True)
    if link.exists() and not link.is_symlink():
        raise ValueError("Unexpected sandbox mount location")
    temporary = link.with_suffix("." + uuid.uuid4().hex)
    try:
        # A relative link works in both the API container and the host's tree.
        temporary.symlink_to(os.path.relpath(workspace, link.parent), target_is_directory=True)
        temporary.replace(link)
        # The display name is informational only. Never use it to select a path.
        temporary.write_text(json.dumps([workspace_id(workspace), name]), encoding="utf-8")
        temporary.replace(link.with_suffix(".json"))
    finally:
        temporary.unlink(missing_ok=True)


def display_name(user_id: str, workspace: Path) -> str:
    try:
        key, name = json.loads(mount_path(user_id).with_suffix(".json").read_text(encoding="utf-8"))
        if key == workspace_id(workspace) and isinstance(name, str):
            return name
    except (OSError, ValueError, TypeError):
        pass
    return workspace.name


def verify_mount(container, workspace: Path):
    # Engines that resolve bind sources only once must never run a command in
    # the previous conversation. Check the actual mount before any tool runs.
    with tempfile.NamedTemporaryFile(dir=workspace, prefix=".mount-check-") as marker:
        result = container.exec_run(["/bin/sh", "-c", 'test -f "$1"', "check",
                                     "/workspace/" + Path(marker.name).name])
        if result.exit_code != 0:
            raise ValueError("Docker did not mount the requested sandbox workspace")
