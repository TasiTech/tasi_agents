"""OnlyOffice configuration and temporary, file-scoped download grants."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import secrets
import time
from dataclasses import dataclass
from urllib.parse import urlsplit

from fastapi import HTTPException
from src.common.config import named_setting


SOURCE_PATH = "/file/onlyoffice/source"
GRANT_TTL = 300
MAX_FILE_SIZE = 16 * 1024 * 1024
DOCUMENT_TYPES = {"docx": "word", "xlsx": "cell", "pptx": "slide"}


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _json_segment(value: dict) -> str:
    return _b64(json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode())


def _decode_segment(value: str) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Invalid JWT segment")
    decoded = json.loads(base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)))
    if not isinstance(decoded, dict):
        raise ValueError("Invalid JWT object")
    return decoded


def _service_url(value: str) -> str:
    url = urlsplit(value)
    if (url.scheme not in {"http", "https"} or not url.hostname or url.username is not None
            or url.query or url.fragment or re.search(r"[\s\\\x00-\x1f\x7f]", value)):
        raise ValueError("Invalid ONLYOFFICE service URL")
    # Validate the port, including malformed IPv6 authorities.
    _ = url.port
    return value.rstrip("/")


@dataclass(frozen=True)
class OnlyOffice:
    viewer_url: str
    storage_url: str
    secret: bytes

    @classmethod
    def from_env(cls) -> OnlyOffice | None:
        viewer = str(named_setting("office_preview", "viewer_url", "TASI_ONLYOFFICE_URL", "")).strip()
        storage = str(named_setting("office_preview", "storage_url", "TASI_ONLYOFFICE_SOURCE_URL", "")).strip()
        secret = str(named_setting("office_preview", "jwt_secret", "TASI_ONLYOFFICE_JWT_SECRET", "")).strip().encode()
        if not viewer and not storage and not secret:
            return None
        try:
            if len(secret) < 32:
                raise ValueError("ONLYOFFICE JWT secret is too short")
            return cls(_service_url(viewer), _service_url(storage), secret)
        except ValueError:
            raise HTTPException(503, "Office viewer configuration is incomplete or invalid") from None

    def source_url(self, ticket: str) -> str:
        return f"{self.storage_url}{SOURCE_PATH}?ticket={ticket}"

    def _signature(self, data: str) -> str:
        return _b64(hmac.digest(self.secret, data.encode("ascii"), "sha256"))

    def sign(self, value: dict) -> str:
        data = f'{_json_segment({"alg": "HS256", "typ": "JWT"})}.{_json_segment(value)}'
        return f"{data}.{self._signature(data)}"

    def authorize_download(self, authorization: str, ticket: str) -> None:
        # DocumentServer signs the exact GET URL under `payload.url` in its
        # outbox JWT. A browser editor token has a different payload shape.
        try:
            if len(authorization) > 8192 or not authorization.startswith("Bearer "):
                raise ValueError
            header, payload, signature = authorization[7:].split(".")
            if not hmac.compare_digest(signature, self._signature(f"{header}.{payload}")):
                raise ValueError
            claims = _decode_segment(payload)
            signed_request = claims.get("payload")
            expires = claims.get("exp")
            if (_decode_segment(header).get("alg") != "HS256" or type(expires) is not int
                    or expires <= time.time() or claims.get("operation", "download") != "download"
                    or not isinstance(signed_request, dict) or signed_request.get("url") != self.source_url(ticket)):
                raise ValueError
        except (ValueError, TypeError):
            raise HTTPException(403, "Document server authorization is invalid") from None

    def editor_config(self, ticket: str, key: str, title: str, extension: str, language: str) -> dict:
        config = {
            "document": {
                "key": key,
                "title": title,
                "fileType": extension,
                "url": self.source_url(ticket),
                "permissions": {"edit": False, "review": False, "comment": False, "fillForms": False,
                                "download": False, "print": False},
            },
            "documentType": DOCUMENT_TYPES[extension],
            "editorConfig": {
                "mode": "view", "lang": language,
                "coEditing": {"mode": "strict", "change": False},
                "customization": {
                    "plugins": False, "macros": False, "macrosMode": "disable",
                    "anonymous": {"request": False},
                    "zoom": {"pptx": -1, "docx": -2, "xlsx": 100}[extension],
                },
            },
            "type": "desktop",
            "width": "100%",
            "height": "100%",
        }
        return {"provider": "onlyoffice", "script_url": self.viewer_url + "/web-apps/apps/api/documents/api.js",
                "config": {**config, "token": self.sign({**config, "exp": int(time.time()) + GRANT_TTL})}}


def grant_key(ticket: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", ticket):
        raise HTTPException(403, "Office preview link is invalid")
    return "onlyoffice:source:" + hashlib.sha256(ticket.encode()).hexdigest()


def issue_grant(database, user_id: str, path: str, doc_id: str, digest: str) -> str:
    ticket = secrets.token_urlsafe(32)
    database.set(grant_key(ticket), {"user_id": user_id, "path": path, "doc_id": doc_id, "digest": digest,
                                    "expires_at": int(time.time()) + GRANT_TTL}, ex=GRANT_TTL)
    return ticket
