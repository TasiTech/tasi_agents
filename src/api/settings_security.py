"""Response filtering and write-only credential handling for configuration APIs."""
from __future__ import annotations

from copy import deepcopy
import re
from urllib.parse import urlsplit, parse_qsl

from fastapi import HTTPException


_SECRET_PARTS = {"key", "apikey", "password", "passwd", "pwd", "secret", "token", "credential", "credentials", "authorization", "cookie"}
_OPAQUE_FIELDS = {"headers", "extra_headers", "extra_body", "extra_params", "env", "args", "session_id", "ca_cert",
                  "default_admin_phone"}


def is_secret_field(key: str, value=None) -> bool:
    words = set(re.sub(r"([a-z])([A-Z])", r"\1_\2", key).lower().replace("-", "_").split("_"))
    # Model token limits and tokenizer options are ordinary configuration.
    if key.lower() in {"max_tokens", "max_output_tokens", "max_completion_tokens", "token_limit", "tokenizer"}:
        return False
    if words & _SECRET_PARTS or key.lower() in _OPAQUE_FIELDS:
        return True
    if isinstance(value, str) and "://" in value:
        try:
            url = urlsplit(value)
            return bool(url.username or url.password or any(is_secret_field(name) for name, _ in parse_qsl(url.query)))
        except ValueError:
            return True
    return False


def redact_config(value, *, include_secret_placeholders: bool = True):
    if isinstance(value, list):
        return [redact_config(item, include_secret_placeholders=include_secret_placeholders) for item in value]
    if not isinstance(value, dict):
        return value
    result = {}
    for key, item in value.items():
        if key.endswith("_configured"):
            continue
        if is_secret_field(key, item):
            if include_secret_placeholders:
                result[key] = {} if isinstance(item, dict) else [] if isinstance(item, list) else ""
            result[key + "_configured"] = bool(item)
        else:
            result[key] = redact_config(item, include_secret_placeholders=include_secret_placeholders)
    return result


def preserve_secrets(incoming, existing):
    """Blank/redacted credentials retain the stored value; other fields replace."""
    if isinstance(incoming, list):
        return [preserve_secrets(item, existing[i] if isinstance(existing, list) and i < len(existing) else None)
                for i, item in enumerate(incoming)]
    if not isinstance(incoming, dict):
        return deepcopy(incoming)
    old = existing if isinstance(existing, dict) else {}
    result = {}
    for key, item in incoming.items():
        if key.endswith("_configured"):
            continue
        sensitive = is_secret_field(key, item) or is_secret_field(key, old.get(key))
        if sensitive and (item is None or item == "" or item == {} or item == []):
            result[key] = deepcopy(old.get(key, item))
        else:
            result[key] = preserve_secrets(item, old.get(key))
    # Preserve omitted credentials when replacing a section or model definition.
    for key, item in old.items():
        if key not in result and is_secret_field(key, item):
            result[key] = deepcopy(item)
    return result


def clear_secrets(config: dict, paths: list[list[str]]) -> None:
    for path in paths:
        if not path or any(not isinstance(part, str) or not part for part in path):
            raise HTTPException(400, "Invalid credential path")
        target = config
        for part in path[:-1]:
            target = target.get(part, {}) if isinstance(target, dict) else {}
        key = path[-1]
        if not isinstance(target, dict) or key not in target or not is_secret_field(key, target[key]):
            raise HTTPException(400, "Invalid credential path")
        target[key] = {} if isinstance(target[key], dict) else [] if isinstance(target[key], list) else ""


def public_brand(config: dict) -> dict[str, str]:
    brand = config.get("brand")
    if not isinstance(brand, dict):
        return {}
    fields = ("name", "short_name", "logo_text", "logo_url", "tagline", "tagline_zh", "tagline_en")
    return {
        key: brand[key] for key in fields
        if isinstance(brand.get(key), str) and not is_secret_field(key, brand[key])
    }


def public_settings(config: dict) -> dict:
    # Explicit DTO: no service addresses, filesystem paths or connection options.
    fields = {
        "theme": {"mode", "theme_preset", "accent_color", "density"},
    }
    return {
        "brand": public_brand(config),
        **{key: {name: item for name, item in redact_config(config.get(key, {}), include_secret_placeholders=False).items() if name in allowed}
           for key, allowed in fields.items()},
        **{key: deepcopy(config[key]) for key in ("default_llm", "default_live_model") if key in config},
        **{key: {name: {} for name in config.get(key, {})} for key in ("llms", "live_models")},
    }
