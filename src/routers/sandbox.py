"""Administrator-only sandbox control plane; no arbitrary host mount/exec API."""
from __future__ import annotations

import os
import tempfile
from contextlib import ExitStack

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import Field
from starlette.concurrency import run_in_threadpool
from starlette.background import BackgroundTask

from src.api.base_api import BaseRequest
from src.api.security import AuthorizedRoute, current_user
from src.agent.sandbox import sandbox_service
from src.agent.sandbox.models import SandboxSettings
from src.agent.vm import configured, docker_execution, required
from src.agent.vm.resources import validate_resources
from src.agent.vm import settings as vm_settings


def administrator():
    actor = current_user()
    if not actor:
        raise HTTPException(401, "Authentication required")
    if actor.get("role") != "admin":
        raise HTTPException(403, "Admin permission required")
    return actor


def deployment_policy(request: Request):
    endpoint = request.scope.get("endpoint")
    if docker_execution() and endpoint in (save_vm_settings, reset_vm_settings, test_vm_connection):
        raise HTTPException(409, "VM node settings unavailable in Docker mode")
    vm_operation = endpoint in (
        vm_instances, vm_stop, vm_cancel, save_vm_settings, reset_vm_settings, test_vm_connection,
        save_vm_execution,
        vm_images, vm_export_image, vm_upload_image, vm_delete_image, vm_save_image,
    )
    if vm_operation and not required():
        raise HTTPException(409, "Virtual machine mode is not enabled")
    if required() and not vm_operation and endpoint is not status:
        raise HTTPException(409, "Only the VM manager is available in virtual machine mode")


router = APIRouter(route_class=AuthorizedRoute, dependencies=[Depends(administrator), Depends(deployment_policy)])


class SettingsRequest(BaseRequest):
    settings: SandboxSettings


class ImageRequest(BaseRequest):
    reference: str = Field(min_length=1, max_length=256)


class SaveImageRequest(ImageRequest):
    workspace_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{24}$")


class InstanceRequest(BaseRequest):
    pass


def invoke(function, *args):
    try:
        return function(*args)
    except (ValueError, PermissionError) as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(503, f"Sandbox backend unavailable: {exc}") from exc


@router.get("/status")
def status():
    return invoke(sandbox_service.status)


class VMRequest(BaseRequest):
    user_id: str = Field(min_length=1, max_length=128)


class VMCancel(VMRequest):
    run_id: str = Field(min_length=1, max_length=256)


class VMSnapshot(VMRequest):
    generation: int = Field(ge=1, strict=True)
    reference: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{0,47}$")


class VMConfiguration(vm_settings.NodeSettings):
    # AuthorizedRoute binds user_id on all JSON requests. The audit actor comes from the session.
    user_id: str | None = None
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")


class VMExecutionRequest(vm_settings.ExecutionSettings):
    user_id: str | None = None


@router.put("/vm/execution")
def save_vm_execution(req: VMExecutionRequest):
    with sandbox_service.image_lock:
        return _save_execution(req)


def _save_execution(req):
    if req.docker is not None and not docker_execution():
        raise HTTPException(422, "Docker settings require a Docker controller")
    if req.archive_id is not None and not docker_execution():
        raise HTTPException(422, "Docker image activation requires the Docker controller")
    value = vm_settings.ExecutionSettings.model_validate(req.model_dump(exclude={"user_id"}))
    try:
        previous = vm_settings.execution()
        if previous.revision != value.revision:
            raise vm_settings.RevisionConflict()
        if docker_execution():
            if not configured():
                raise HTTPException(503, "Docker execution controller unavailable")
            if "archive_id" not in req.model_fields_set:
                value.archive_id = previous.archive_id
            if value.docker is None:
                value.docker = previous.docker
        # Without a provisioned node the administrator can preconfigure a policy.
        # The executor independently enforces its capabilities on every run.
        if configured():
            inventory = vm_operation("instances")
            runtimes = inventory.get("runtimes", ["docker"])
            if not isinstance(runtimes, list) or value.runtime not in runtimes:
                raise HTTPException(503, "VM runtime is not supported by the node")
            if value.runtime == "docker" and value.docker is not None:
                from src.agent.vm.resources import validate_docker
                capabilities = inventory.get("docker_capabilities")
                if not isinstance(capabilities, dict):
                    raise HTTPException(503, "Docker policy is not supported by the node")
                try:
                    validate_docker(value.docker, capabilities)
                except ValueError as exc:
                    raise HTTPException(422, str(exc)) from None
            if value.resources is not None:
                try:
                    caps = validate_resources(inventory.get("resource_caps"))
                except ValueError:
                    raise HTTPException(503, "VM node does not support resource settings") from None
                if any(size > caps[key] for key, size in value.resources.items()):
                    raise HTTPException(422, "VM resources exceed node limits")
        if value.archive_id is not None and value.runtime == "docker":
            from src.agent.vm.wire import prepare_stored_image
            try:
                prepare_stored_image(value.archive_id)
            except ValueError:
                raise HTTPException(422, "Docker image validation failed") from None
            except (RuntimeError, OSError, EOFError):
                raise HTTPException(503, "Docker image preparation unavailable") from None
        vm_settings.update_execution(value, current_user()["user_id"])
    except vm_settings.RevisionConflict:
        raise HTTPException(409, "VM execution settings changed. Refresh before retrying.") from None
    except vm_settings.SettingsUnavailable:
        raise HTTPException(503, "VM execution settings unavailable") from None
    return status()


def _change_vm_settings(node, revision):
    try:
        vm_settings.update(node, revision, current_user()["user_id"])
    except vm_settings.RevisionConflict:
        raise HTTPException(409, "VM settings changed. Refresh before retrying.") from None
    except vm_settings.SettingsUnavailable:
        raise HTTPException(503, "VM settings unavailable") from None
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from None
    return status()


@router.put("/vm/settings")
def save_vm_settings(req: VMConfiguration):
    node = vm_settings.NodeSettings(host=req.host, port=req.port, users=req.users)
    return _change_vm_settings(node, req.revision)


@router.delete("/vm/settings")
def reset_vm_settings(revision: str = Query(pattern=r"^[a-f0-9]{64}$")):
    return _change_vm_settings(None, revision)


@router.post("/vm/test")
def test_vm_connection(req: VMConfiguration):
    from src.agent.vm.wire import probe
    if not req.host:
        raise HTTPException(400, "VM host is required")
    try:
        if vm_settings.current().revision != req.revision:
            raise HTTPException(409, "VM settings changed. Refresh before retrying.")
        if not all(vm_settings.tls_state().values()):
            raise HTTPException(503, "VM mutual TLS files are not configured")
        probe(req.host, req.port)
    except (RuntimeError, OSError, EOFError, ValueError, KeyError):
        raise HTTPException(503, "VM connection failed. Check the node and mutual TLS configuration.") from None
    return {"connected": True}


def vm_operation(operation, **params):
    from src.agent.vm.wire import admin
    try:
        return admin(operation, **params)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    except (OSError, EOFError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Virtual machine service unavailable") from exc


@router.get("/vms")
def vm_instances():
    return vm_operation("instances")


@router.post("/vms/stop")
def vm_stop(req: VMRequest):
    if not vm_operation("stop", user_id=req.user_id):
        raise HTTPException(409, "VM is busy or unavailable")
    return {"stopped": True}


@router.post("/vms/cancel")
def vm_cancel(req: VMCancel):
    from src.agent.runtime.service import run_service
    if not vm_operation("cancel", user_id=req.user_id, run_id=req.run_id):
        raise HTTPException(409, "VM run is no longer active")
    try:
        run_service.cancel(req.user_id, req.run_id, actor=current_user()["user_id"])
    except KeyError:
        pass  # Direct chats do not have a background run record.
    return {"cancelled": True}


@router.post("/vms/save-image")
def vm_save_image(req: VMSnapshot):
    from src.agent.vm.wire import SnapshotError, snapshot_image

    if not docker_execution():
        raise HTTPException(409, "Saving images requires the Docker controller")
    limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
    store = invoke(sandbox_service.vm_image_store)
    try:
        with tempfile.TemporaryFile() as stream:
            snapshot_image(req.user_id, req.generation, req.reference, stream, limit)
            return {"image": store.upload(stream, req.reference + ".tar.gz", source="snapshot")}
    except SnapshotError as exc:
        status_code, message = {
            "conflict": (409, "The container is busy or has changed. Refresh and try again."),
            "not_found": (404, "The user container could not be found."),
            "size": (413, "The image archive exceeds the size limit."),
        }.get(str(exc), (503, "Could not save the container image."))
        raise HTTPException(status_code, message) from None
    except (OSError, EOFError, ValueError, RuntimeError):
        raise HTTPException(503, "Could not save the container image.") from None


@router.put("/settings")
def save_settings(req: SettingsRequest):
    return {"settings": invoke(sandbox_service.save_settings, req.settings)}


@router.get("/images")
def images():
    return {"images": invoke(sandbox_service.images)}


@router.get("/images/{image_id}/export")
def export_image(image_id: str):
    return _download_archive(sandbox_service.export_image(image_id))


def _download_archive(archive):
    with ExitStack() as stack:
        filename, stream = invoke(stack.enter_context, archive)
        length = stream.seek(0, os.SEEK_END)
        stream.seek(0)
        headers = {"Content-Disposition": f'attachment; filename="{filename}"',
                   "Content-Length": str(length), "X-Content-Type-Options": "nosniff"}
        content_type = "application/gzip" if filename.endswith((".tar.gz", ".tgz")) else "application/x-tar"
        return StreamingResponse(iter(lambda: stream.read(1024 * 1024), b""), media_type=content_type,
                                 headers=headers, background=BackgroundTask(stack.pop_all().close))


@router.post("/images/upload")
async def upload(request: Request, filename: str = "image.tar"):
    return {"images": await _receive_archive(request, filename, sandbox_service.load_image)}


async def _receive_archive(request: Request, filename: str, store, *args):
    # Stream a docker-save archive to disk, never extract it on the API host.
    if not filename.lower().endswith((".tar", ".tar.gz", ".tgz")):
        raise HTTPException(400, "Upload a docker save .tar/.tar.gz/.tgz archive")
    limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
    length = request.headers.get("content-length")
    if length and int(length) > limit:
        raise HTTPException(413, "Image archive exceeds upload limit")
    with tempfile.TemporaryFile() as stream:
        size = 0
        async for chunk in request.stream():
            size += len(chunk)
            if size > limit:
                raise HTTPException(413, "Image archive exceeds upload limit")
            await run_in_threadpool(stream.write, chunk)
        if not size:
            raise HTTPException(400, "Image archive is empty")
        stream.seek(0)
        return await run_in_threadpool(invoke, store, stream, *args)


# Uploads remain inert until an administrator selects one on a Docker deployment.
@router.get("/vm/images")
def vm_images():
    return invoke(sandbox_service.vm_image_inventory)


@router.post("/vm/images/upload")
async def vm_upload_image(request: Request, filename: str = "image.tar"):
    store = await run_in_threadpool(invoke, sandbox_service.vm_image_store)
    return {"image": await _receive_archive(request, filename, store.upload, filename)}


@router.get("/vm/images/{archive_id}/export")
def vm_export_image(archive_id: str):
    store = invoke(sandbox_service.vm_image_store)
    return _download_archive(store.export(archive_id))


@router.post("/vm/images/delete")
def vm_delete_image(req: ImageRequest):
    with sandbox_service.image_lock:
        if docker_execution() and invoke(vm_settings.execution).archive_id == req.reference:
            raise HTTPException(409, "Switch to another image before deleting the active archive")
        store = invoke(sandbox_service.vm_image_store)
        invoke(store.delete, req.reference)
    return {"deleted": req.reference}


@router.post("/images/delete")
def delete_image(req: ImageRequest):
    invoke(sandbox_service.delete_image, req.reference)
    return {"deleted": req.reference}


@router.get("/instances")
def instances():
    return {"instances": invoke(sandbox_service.instances)}


@router.post("/instances")
def create_instance(req: InstanceRequest):
    actor = current_user()
    owner = req.user_id or actor["user_id"]
    from src.api.sys_api.user_api import _read_user_store
    if owner not in _read_user_store().get("users", {}):
        raise HTTPException(404, "Sandbox owner user not found")
    return {"instance": invoke(sandbox_service.create_instance, owner)}


@router.post("/instances/{container_id}/save-image")
def save_instance_image(container_id: str, req: SaveImageRequest):
    return {"image": invoke(sandbox_service.save_instance_image, container_id, req.reference, req.workspace_id)}


@router.post("/instances/{container_id}/{action}")
def instance_action(container_id: str, action: str):
    return {"instance": invoke(sandbox_service.instance_action, container_id, action)}


@router.post("/probe")
def probe():
    actor = current_user()
    return invoke(sandbox_service.run, actor["user_id"], ["/bin/sh", "-c", "printf sandbox-ok"], None, 10)
