"""VM enforcement is a deployment boundary, never an agent or request option."""

import os
import sys
from pathlib import Path

# Keep the two supervised runtimes on different sockets. Legacy controllers
# used other socket names and cannot accept this release's tool traffic.
CONTROLLER_SOCKET = Path("/run/tasi-execution/kata-v1.sock")


def controller_socket():
    directory = Path(os.getenv("TASI_DEV_EXECUTION_SOCKET_DIR") or CONTROLLER_SOCKET.parent)
    if os.getenv("TASI_DOCKER_RUNTIME") == "docker":
        return directory / "docker-v1.sock"
    return directory / CONTROLLER_SOCKET.name


def docker_execution() -> bool:
    """Explicit deployment option. Never select Docker on a VM connection failure."""
    return (os.getenv("TASI_EXECUTION_BACKEND", "").strip().lower() == "docker"
            and os.getenv("TASI_REQUIRE_VM", "").strip().lower() == "false"
            and os.getenv("TASI_ALLOW_LOCAL_EXECUTION", "").strip().lower() == "false"
            and not any(os.getenv(key, "").strip() for key in (
                "TASI_VM_HOST", "TASI_VM_PORT", "TASI_VM_CA", "TASI_VM_CERT", "TASI_VM_KEY", "TASI_VM_USERS")))


def local_development() -> bool:
    """A legacy opt-out alone must never expose a Web host after an upgrade."""
    return (not os.getenv("TASI_EXECUTION_BACKEND", "").strip()
            and os.getenv("TASI_REQUIRE_VM", "").strip().lower() == "false"
            and os.getenv("TASI_ALLOW_LOCAL_EXECUTION", "").strip().lower() == "true"
            and not any(os.getenv(key, "").strip() for key in (
                "TASI_VM_HOST", "TASI_VM_PORT", "TASI_VM_CA", "TASI_VM_CERT", "TASI_VM_KEY", "TASI_VM_USERS")))


def validate_bind(host: str) -> None:
    """Constrain the source launcher. The offline package checks host port mappings."""
    if local_development() and host not in {"127.0.0.1", "::1", "localhost"}:
        raise ValueError("Local development execution requires a loopback bind address")


def _local_admin(user_id: str) -> bool:
    """Revalidate the owner of a background turn even after the request has ended."""
    if not user_id or not user_id.strip():
        return False
    try:
        from src.api.sys_api.user_api import _read_user_store
        account = _read_user_store()["users"].get(user_id)
        return bool(account and account.get("user_id") == user_id and account.get("role") == "admin")
    except Exception:
        return False


def required(user_id: str | None = None) -> bool:
    # Only the process-local worker bridge identifies a guest. In particular,
    # an environment variable, a chat option or an Agent field cannot do so.
    bridge = sys.modules.get(__name__ + ".bridge")
    if getattr(bridge, "channel", None) is not None:
        return False
    if not local_development():
        return True
    # The standalone node and guest images intentionally exclude the Web API.
    security = sys.modules.get("src.api.security")
    actor = security.current_user() if security is not None else None
    if actor is not None:
        if actor.get("role") != "admin" or (user_id is not None and actor.get("user_id") != user_id):
            return True
    # A call without an owner describes the deployment, never grants execution.
    return user_id is not None and not _local_admin(user_id)


def configured() -> bool:
    """Configuration presence only. The live connection checks availability."""
    if docker_execution():
        if not controller_socket().is_socket():
            return False
        from . import wire
        try:
            return wire.admin("isolation") is True
        except (OSError, RuntimeError, EOFError, ValueError, KeyError):
            return False
    from .settings import current, tls_state
    return bool(current().node.host) and all(tls_state().values())


def allowed_users() -> set[str]:
    if docker_execution():
        default = "*" if os.getenv("TASI_DEV_EXECUTION_SOCKET_DIR") else ""
        values = os.getenv("TASI_DOCKER_USERS", default).strip()
        if values == "*":
            return {"*"}
        users = {v.strip() for v in values.split(",") if v.strip()}
        return users if "*" not in users else set()
    from .settings import current
    return set(current().node.users)


def authorize(user_id: str) -> None:
    """The operator opts in each tool user, or explicitly enables all users."""
    allowed = allowed_users()
    if not user_id or (user_id not in allowed and "*" not in allowed):
        raise PermissionError("Tool execution is not enabled for this account")
