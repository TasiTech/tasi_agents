import unicodedata
from typing import Any

from src.apps.constants import NON_INTERRUPT_PATTERN, NON_INTERRUPT_TOKENS


def normalize_interrupt_text(text: Any) -> str:
    if text is None:
        return ""
    normalized = unicodedata.normalize("NFKC", str(text)).strip().casefold()
    return NON_INTERRUPT_PATTERN.sub("", normalized)


def _is_non_interrupt_sequence(text: str) -> bool:
    if not text:
        return False
    reachable = {0}
    for start in range(len(text)):
        if start not in reachable:
            continue
        for token in NON_INTERRUPT_TOKENS:
            if text.startswith(token, start):
                reachable.add(start + len(token))
        if len(text) in reachable:
            return True
    return False


def has_complete_interrupt_intent(text: Any, normalized_text: str | None = None) -> bool:
    normalized = normalize_interrupt_text(text) if normalized_text is None else normalized_text
    if not normalized or _is_non_interrupt_sequence(normalized):
        return False
    return len(normalized) > 2


def should_interrupt_message(message: Any) -> bool:
    text = getattr(message, "text", None)
    normalized = normalize_interrupt_text(text)
    return has_complete_interrupt_intent(text, normalized)
