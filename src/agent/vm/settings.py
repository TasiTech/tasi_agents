"""Web-only VM routing configuration. TLS material belongs to the deployment."""
from __future__ import annotations

import hashlib
import ipaddress
import json
import logging
import os
import re
import uuid
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from .resources import validate_docker, validate_resources

KEY = "system:vm:client:v1"
EXECUTION_KEY = "system:vm:execution:v1"
DEFAULT_PORT = 9743
LOG = logging.getLogger(__name__)


class RevisionConflict(Exception):
    pass


class SettingsUnavailable(RuntimeError):
    pass


class ExecutionSettings(BaseModel):
    """A platform-wide choice inside the VM. None inherits the node's sizing."""
    model_config = ConfigDict(extra="forbid", strict=True)
    runtime: Literal["docker", "native"]
    resources: dict[str, int] | None
    archive_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    docker: dict | None = None
    revision: str = Field(pattern=r"^[a-f0-9]{32}$")

    @field_validator("resources")
    @classmethod
    def resources_in_range(cls, value):
        return None if value is None else validate_resources(value)

    @field_validator("docker")
    @classmethod
    def docker_policy(cls, value):
        return None if value is None else validate_docker(value)

    def run_fields(self) -> dict:
        # An old node must refuse an unsupported mode or size, never ignore it.
        if (self.archive_id is not None or self.docker is not None) and self.runtime == "docker":
            from . import docker_execution
            if not docker_execution():
                raise SettingsUnavailable("Docker image is not available in this deployment")
            fields: dict = {"type": "run_image"}
            if self.archive_id is not None:
                fields["archive_id"] = self.archive_id
            if self.docker is not None:
                fields.update(type="run_docker", docker=self.docker)
            if self.resources is not None:
                fields["resources"] = self.resources
            return fields
        operation = "run_native" if self.runtime == "native" else "run"
        if self.resources is None:
            return {"type": operation}
        return {"type": "run_sized" if operation == "run" else operation, "resources": self.resources}


def _execution_key():
    from . import docker_execution
    if not docker_execution():
        return EXECUTION_KEY
    if os.getenv("TASI_DOCKER_RUNTIME") == "docker":
        return "system:docker:runc:execution:v1"
    return "system:docker:execution:v1"


def execution() -> ExecutionSettings:
    try:
        stored = _store().get(_execution_key())
        if stored is None:
            return ExecutionSettings(runtime="docker", resources=None, revision="0" * 32)
        return ExecutionSettings.model_validate(stored)
    except Exception:
        raise SettingsUnavailable("VM execution settings unavailable") from None


def update_execution(settings: ExecutionSettings, actor: str) -> None:
    from . import local_development
    if local_development():
        raise PermissionError("VM settings unavailable in local development")
    previous = execution()
    if previous.revision != settings.revision:
        raise RevisionConflict()
    # Compare the original shape as well as the revision. Earlier deployments
    # stored policies without an archive_id field.
    expected = None if previous.revision == "0" * 32 else previous.model_dump(exclude_unset=True)
    value = {**settings.model_dump(), "revision": uuid.uuid4().hex}
    try:
        changed = _store().compare_and_set_json(_execution_key(), expected, value)
    except Exception:
        raise SettingsUnavailable("Could not save VM execution settings") from None
    if not changed:
        raise RevisionConflict()
    LOG.info("VM execution settings updated by %s: %s, %s", actor, settings.runtime, settings.resources)


class NodeSettings(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    host: str = Field(max_length=253)
    port: int = Field(ge=1, le=65535)
    users: list[str] = Field(max_length=4096)

    @field_validator("host")
    @classmethod
    def hostname(cls, value):
        value = value.strip().lower()
        if not value:
            return ""
        if "%" in value:
            raise ValueError("Invalid VM host")
        try:
            address = ipaddress.ip_address(value)
        except ValueError:
            if (re.fullmatch(r"[0-9.]+", value) or any(
                    not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                    for label in value.split("."))):
                raise ValueError("Use a hostname or IP without a protocol, port or path") from None
            return value
        if address.is_unspecified or address.is_multicast or address.is_link_local:
            raise ValueError("Invalid VM host")
        return str(address)

    @field_validator("users")
    @classmethod
    def user_list(cls, values):
        if values == ["*"]:
            return values
        users = list(dict.fromkeys(item.strip() for item in values))
        if any(not uid or len(uid) > 128 or not uid.isprintable()
               or any(c in uid for c in "*,/\\") or any(c.isspace() for c in uid)
               for uid in users):
            raise ValueError("Invalid user list")
        return users


def tls_state() -> dict[str, bool]:
    # Never serialize server paths, PEM contents or key names in API responses.
    return {key: os.path.isfile(os.getenv("TASI_VM_" + key.upper(), "")) for key in ("ca", "cert", "key")}


@dataclass(frozen=True)
class ClientSettings:
    node: NodeSettings
    source: str
    revision: str

    def public(self):
        return {**self.node.model_dump(), "source": self.source, "revision": self.revision, "tls": tls_state()}


def _deployment() -> NodeSettings:
    from . import local_development
    if local_development():
        return NodeSettings(host="", port=DEFAULT_PORT, users=[])
    try:
        users = os.getenv("TASI_VM_USERS", "")
        if "*" in users and users != "*":
            raise ValueError("Wildcard must be explicit")
        return NodeSettings(
            host=os.getenv("TASI_VM_HOST", ""),
            port=int(os.getenv("TASI_VM_PORT", "") or DEFAULT_PORT),
            users=[s for s in users.split(",") if s.strip()],
        )
    except ValueError:
        # An operator can replace a malformed deployment default in the UI.
        return NodeSettings(host="", port=DEFAULT_PORT, users=[])


def _resolve(stored) -> ClientSettings:
    if stored is None:
        source, node, token = "deployment", _deployment(), ""
    else:
        if not isinstance(stored, dict) or not isinstance(stored.get("version"), str):
            raise SettingsUnavailable("Unreadable VM settings")
        try:
            node = NodeSettings.model_validate(stored.get("node"))
        except ValidationError:
            raise SettingsUnavailable("Unreadable VM settings") from None
        source, token = "admin", stored["version"]
    fingerprint = json.dumps([source, node.model_dump(), token], sort_keys=True)
    return ClientSettings(node, source, hashlib.sha256(fingerprint.encode()).hexdigest())


def _store():
    from src.agent.sandbox.service import _db
    return _db()


def current() -> ClientSettings:
    from . import local_development
    if local_development():
        return _resolve(None)
    try:
        return _resolve(_store().get(KEY))
    except Exception:
        # Never restore a broad deployment allowlist after a storage failure.
        raise SettingsUnavailable("VM settings unavailable") from None


def update(node: NodeSettings | None, revision: str, actor: str) -> None:
    from . import local_development
    if local_development():
        raise PermissionError("VM settings unavailable in local development")
    if node is not None and not node.host and node.users:
        raise ValueError("Configure a VM node before enabling tool users")
    try:
        db = _store()
        previous = db.get(KEY)
        if _resolve(previous).revision != revision:
            raise RevisionConflict()
        value = {"version": uuid.uuid4().hex, "node": node.model_dump()} if node is not None else None
        if not db.compare_and_set_json(KEY, previous, value):
            raise RevisionConflict()
    except RevisionConflict:
        raise
    except Exception:
        raise SettingsUnavailable("Could not save VM settings") from None
    LOG.info("VM settings %s by %s", "updated" if node is not None else "reset", actor)
