#!/usr/bin/env python3
"""Shared helpers for the solution document generator skill."""

from __future__ import annotations

import json
from pathlib import Path


REQUIRED_FIELDS = [
    "project_name",
    "document_title",
    "customer",
    "author",
    "date",
    "summary",
    "sections",
    "milestones",
    "risks",
    "next_actions",
]


def load_payload(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = [field for field in REQUIRED_FIELDS if field not in data]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
    return data


def save_payload(path: Path, payload: dict) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def iter_image_slots(payload: dict):
    cover_image = payload.get("cover_image")
    if isinstance(cover_image, dict):
        yield "cover", cover_image

    summary_image = payload.get("summary_image")
    if isinstance(summary_image, dict):
        yield "summary", summary_image

    for index, section in enumerate(payload.get("sections", []), start=1):
        image = section.get("image")
        if isinstance(image, dict):
            yield f"section-{index}", image


def resolve_image_path(base_dir: Path, image: dict) -> Path | None:
    raw_path = image.get("path")
    if not raw_path:
        return None
    path = Path(raw_path)
    if not path.is_absolute():
        path = base_dir / path
    return path if path.exists() else None


def build_image_credit(image: dict) -> str:
    creator = image.get("creator") or "unknown creator"
    source = image.get("source") or image.get("provider") or "unknown source"
    license_name = image.get("license") or "license unknown"
    source_url = image.get("source_url") or image.get("image_url")
    credit = f"Image: {creator} | {source} | {license_name}"
    if source_url:
        credit += f" | {source_url}"
    return credit
