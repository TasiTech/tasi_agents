import json
from typing import Any


SENSITIVE_KEY_PARTS = ("api_key", "apikey", "authorization", "access_token", "refresh_token", "secret", "password")
PAYLOAD_KEYS = {
    "messages",
    "input",
    "inputs",
    "documents",
    "query",
    "content",
    "tools",
    "image_url",
    "image_base64",
    "audio",
}


def summarize_model_request(body: dict[str, Any]) -> str:
    summary: dict[str, Any] = {}
    for key, value in (body or {}).items():
        key_text = str(key)
        lower_key = key_text.lower()
        if _is_sensitive_key(lower_key):
            summary[key_text] = "<redacted>"
            continue
        if lower_key in PAYLOAD_KEYS:
            _add_payload_shape(summary, key_text, value)
            continue
        summary[key_text] = _summarize_value(value)
    return json.dumps(summary, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _add_payload_shape(summary: dict[str, Any], key: str, value: Any) -> None:
    if key == "messages" and isinstance(value, list):
        summary["message_count"] = len(value)
        roles = [item.get("role") for item in value if isinstance(item, dict) and item.get("role")]
        if roles:
            summary["message_roles"] = roles[:8]
        return
    if key in {"input", "inputs", "documents"} and isinstance(value, list):
        summary[f"{key}_count"] = len(value)
        return
    if key == "tools" and isinstance(value, list):
        summary["tool_count"] = len(value)
        return
    if key == "input" and isinstance(value, dict):
        summary["input_keys"] = sorted(str(item_key) for item_key in value.keys())[:12]
        return
    summary[f"{key}_type"] = type(value).__name__


def _summarize_value(value: Any, depth: int = 0) -> Any:
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return value if len(value) <= 160 else f"{value[:157]}..."
    if isinstance(value, dict):
        if depth >= 2:
            return {"type": "dict", "keys": sorted(str(key) for key in value.keys())[:12]}
        result: dict[str, Any] = {}
        for key, item_value in value.items():
            key_text = str(key)
            lower_key = key_text.lower()
            if _is_sensitive_key(lower_key):
                result[key_text] = "<redacted>"
            elif lower_key in PAYLOAD_KEYS:
                nested: dict[str, Any] = {}
                _add_payload_shape(nested, key_text, item_value)
                result[key_text] = nested
            else:
                result[key_text] = _summarize_value(item_value, depth + 1)
        return result
    if isinstance(value, list):
        if len(value) <= 6 and all(item is None or isinstance(item, (bool, int, float, str)) for item in value):
            return [_summarize_value(item, depth + 1) for item in value]
        return {"type": "list", "len": len(value)}
    return str(value)


def _is_sensitive_key(lower_key: str) -> bool:
    return any(part in lower_key for part in SENSITIVE_KEY_PARTS)
