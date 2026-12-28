"""VM attachments: bind catalog IDs, recheck at dispatch, never parse on the API."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from fastapi import HTTPException

from src.agent import vm
from src.agent.sandbox import sandbox_service
from src.agent.sandbox.files import attachment_path, open_file, put_missing, safe_name
from src.agent.tools.workspace_paths import get_workspace_base_path, normalize_user_id
from src.api.security import bind_user_id
from src.common import ConversationOperResultCode, S3Conn, database_client, random_uuid
from src.common.history import append_history_record, load_history_records
from src.common.session_documents import (
    SESSION_CONTEXT_RECORD_TYPE, SessionContextAddResponse, SessionContextDoc, _coerce_doc_info,
)
from src.common.session_store import normalize_session_id
from src.doc_processor.parser.image_parser import is_image_document

from .transfer import _MAX_FILES, _TOTAL, _relative


def _authorized(user):
    user = bind_user_id(user, self_only=True)
    try:
        vm.authorize(user)
    except PermissionError as exc:
        raise HTTPException(403, "VM attachments are not enabled for this account") from exc
    return user


def _owner(user):
    base = get_workspace_base_path()
    if base is None:
        raise RuntimeError("A workspace is required for VM files")
    root = base / normalize_user_id(user)
    if root.is_symlink() or root.is_junction() or root.resolve().parent != base:
        raise PermissionError("Invalid user workspace")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    return root


def _limit():
    return min(_TOTAL, sandbox_service.settings().max_file_mb * 1024**2)


def _name(filename):
    if (not isinstance(filename, str) or filename != safe_name(filename)
            or len(filename.encode()) > 210):
        raise ValueError("Invalid VM attachment name")
    _relative(attachment_path("doc", filename))
    return filename


async def upload(req, files, mode):
    """Unique immutable object keys keep repeated display names independent."""
    user = _authorized(req.user_id)
    root = _owner(user)
    if not 1 <= len(files) <= _MAX_FILES:
        raise HTTPException(413, "Invalid VM attachment count")
    remaining, ids = _TOTAL, []
    limit = _limit()
    for file in files:
        try:
            name = _name(file.filename)
        except ValueError as exc:
            raise HTTPException(400, "Invalid attachment name") from exc
        data = await file.read(min(limit, remaining) + 1)
        if len(data) > min(limit, remaining):
            raise HTTPException(413, "VM attachment budget exceeded")
        remaining -= len(data)
        doc_id = random_uuid()
        key = f"{doc_id}-{name}"
        if mode == "local":
            with open_file(root, "docs/" + key, write=True) as target:
                target.write(data)
            location = str(root / "docs" / key)
        elif mode == "s3":
            bucket = (user + "_docs").lower()
            if not S3Conn().put(bucket, key, data):
                raise HTTPException(503, "VM attachment storage unavailable")
            location = bucket + "/" + key
        else:
            raise HTTPException(503, "Unsupported VM attachment storage")
        metadata = {
            "doc_id": doc_id, "user_id": user, "doc_name": name, "size": len(data),
            "doc_type": "image" if is_image_document(name) else "document",
            "doc_store_mode": mode, "doc_location": location, "doc_version": req.doc_version or "",
            "doc_hash": hashlib.md5(data, usedforsecurity=False).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest(), "content_type": file.content_type or "",
        }
        database_client.hset(f"documents_{user}", doc_id, json.dumps(metadata))
        ids.append(doc_id)
    return ids


def _document(user, doc_id):
    """History identifies candidates only. All ownership and storage data is server-side."""
    if not isinstance(doc_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", doc_id):
        return None
    record = database_client.hget(f"documents_{user}", doc_id)
    if not record:
        return None
    try:
        info = _coerce_doc_info(record)
        if (not isinstance(info, dict) or info.get("user_id") != user or info.get("doc_id") != doc_id
                or type(info.get("size")) is not int or info["size"] < 0):
            return None
        name = _name(info.get("doc_name"))
        # Older uploads used the display name as the object key. Only accept their
        # exact owner directory/bucket and compare the original digest before use.
        key = f"{doc_id}-{name}" if "sha256" in info else name
        if info.get("doc_store_mode") == "local":
            expected = _owner(user) / "docs" / key
            if Path(info["doc_location"]) != expected:
                return None
        elif info.get("doc_store_mode") == "s3":
            if info["doc_location"].replace("\\", "/") != (user + "_docs").lower() + "/" + key:
                return None
        else:
            return None
        return {**info, "key": key}
    except (AttributeError, ValueError, KeyError, TypeError):
        return None


def bind(req):
    response, _ = bind_session(_authorized(req.user_id), req.session_id, req.doc_ids)
    return response


def bind_session(user, session, doc_ids):
    session = session.strip()
    if not session or len(session) > 256 or not 1 <= len(doc_ids) <= _MAX_FILES:
        raise HTTPException(400, "A session and valid attachment list are required")
    limit, remaining = _limit(), _TOTAL
    attachments, docs = [], []
    for doc_id in dict.fromkeys(doc_ids):
        info = _document(user, doc_id)
        if not info:
            raise HTTPException(404, "Attachment not available to this user")
        if info["size"] > min(remaining, limit):
            raise HTTPException(413, "VM attachment budget exceeded")
        remaining -= info["size"]
        name = info["doc_name"]
        attachments.append({"doc_id": doc_id, "filename": name, "size_bytes": info["size"],
                            "kind": "image" if is_image_document(name) else "document"})
        docs.append(SessionContextDoc(doc_id=doc_id, filename=name, status="ready", char_count=0,
                                      message="Bound for processing in the user's VM"))
    append_history_record(SESSION_CONTEXT_RECORD_TYPE, "Files attached for processing in the user's VM.",
                          user_id=user, session_id=session, source="vm_attachment",
                          extra={"doc_ids": [doc.doc_id for doc in docs], "attachments": attachments})
    return SessionContextAddResponse(result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
                                     result_message="VM attachments bound", docs=docs), attachments


def _history(user, session):
    documents = {}
    for record in load_history_records(user_id=user, session_id=session, limit=None):
        if (record.get("type") != SESSION_CONTEXT_RECORD_TYPE or record.get("user_id") != user
                or not record.get("session_id")
                or normalize_session_id(record["session_id"]) != normalize_session_id(session)):
            continue
        extra = record.get("extra")
        if isinstance(extra, dict) and isinstance(extra.get("doc_ids"), list):
            for doc_id in extra["doc_ids"][-_MAX_FILES:]:
                if isinstance(doc_id, str):
                    documents.pop(doc_id, None)
                    documents[doc_id] = None
    return list(documents)[-_MAX_FILES:]


def stage(context, directory, limit):
    """Restore only still-authorized, unchanged uploads from this user's session."""
    user = context.user_id
    vm.authorize(user)
    root = _owner(user)
    remaining = _TOTAL
    sources = {}
    for doc_id in _history(user, context.session_id):
        info = _document(user, doc_id)
        if not info:
            continue
        if info["size"] > min(limit, remaining):
            raise ValueError("VM attachment budget exceeded")
        if info["doc_store_mode"] == "local":
            try:
                with open_file(root, "docs/" + info["key"]) as source:
                    data = source.read(info["size"] + 1)
            except FileNotFoundError:
                continue
        else:
            response = S3Conn().conn.get_object(Bucket=(user + "_docs").lower(), Key=info["key"])
            try:
                data = response["Body"].read(info["size"] + 1)
            finally:
                response["Body"].close()
        if len(data) != info["size"]:
            continue
        if "sha256" in info:
            if hashlib.sha256(data).hexdigest() != info["sha256"]:
                continue
        elif hashlib.md5(data, usedforsecurity=False).hexdigest() != info.get("doc_hash"):
            continue
        remaining -= len(data)
        path = attachment_path(doc_id, info["doc_name"])
        put_missing(directory, path, data)
        sources[path] = {"doc_id": doc_id, "filename": info["doc_name"]}
    return sources
