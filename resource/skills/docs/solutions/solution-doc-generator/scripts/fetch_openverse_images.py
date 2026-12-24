#!/usr/bin/env python3
"""Fetch open-license images from Openverse for a solution JSON payload."""

from __future__ import annotations

import argparse
import mimetypes
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests

from solution_utils import iter_image_slots, load_payload, save_payload


OPENVERSE_API = "https://api.openverse.org/v1/images/"
DEFAULT_LICENSE = "cc0,pdm"
USER_AGENT = "solution-doc-generator/1.0"


def slugify(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", text.strip().lower())
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "image"


def choose_result(results: list[dict]) -> dict | None:
    candidates = [item for item in results if item.get("url") or item.get("thumbnail")]
    if not candidates:
        return None

    def score(item: dict) -> tuple[int, int, int]:
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
        landscape = 1 if width >= height else 0
        return (landscape, width * height, width)

    return sorted(candidates, key=score, reverse=True)[0]


def infer_extension(url: str, content_type: str | None) -> str:
    parsed = urlparse(url)
    suffix = Path(parsed.path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".webp"}:
        return suffix
    if content_type:
        guessed = mimetypes.guess_extension(content_type.split(";")[0].strip())
        if guessed:
            return ".jpg" if guessed == ".jpe" else guessed
    return ".jpg"


def search_openverse(query: str, page_size: int, license_filter: str, timeout: int) -> dict | None:
    response = requests.get(
        OPENVERSE_API,
        params={
            "q": query,
            "page_size": page_size,
            "license": license_filter,
            "mature": "false",
        },
        headers={"User-Agent": USER_AGENT},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    return choose_result(payload.get("results", []))


def populate_image_metadata(image: dict, result: dict, relative_path: str) -> None:
    image["path"] = relative_path
    image["image_url"] = result.get("url") or result.get("thumbnail")
    image["source_url"] = result.get("foreign_landing_url") or result.get("creator_url") or image.get("image_url")
    image["source"] = "Openverse"
    image["provider"] = result.get("provider") or result.get("source")
    image["creator"] = result.get("creator")
    license_name = result.get("license") or ""
    license_version = result.get("license_version") or ""
    image["license"] = f"{license_name} {license_version}".strip()
    image["caption"] = image.get("caption") or result.get("title") or image.get("query") or "Illustration"
    image["alt_text"] = image.get("alt_text") or image["caption"]


def display_path(path: Path, base_dir: Path) -> str:
    try:
        return str(path.relative_to(base_dir))
    except ValueError:
        return str(path)


def fetch_images_for_payload(
    payload: dict,
    payload_path: Path,
    output_dir: Path,
    page_size: int,
    license_filter: str,
    timeout: int,
    only_missing: bool,
    dry_run: bool,
) -> dict:
    base_dir = payload_path.parent
    for slot_name, image in iter_image_slots(payload):
        query = image.get("query")
        existing_path = image.get("path")
        if not query:
            continue
        if only_missing and existing_path:
            candidate = Path(existing_path)
            if not candidate.is_absolute():
                candidate = base_dir / candidate
            if candidate.exists():
                continue

        result = search_openverse(query, page_size, license_filter, timeout) if not dry_run else {
            "title": f"Dry run result for {query}",
            "license": "cc0",
            "license_version": "1.0",
            "provider": "openverse",
            "url": "https://example.invalid/dry-run.jpg",
            "foreign_landing_url": "https://example.invalid/source",
            "creator": "dry-run",
        }
        if not result:
            continue

        stem = slugify(f"{slot_name}-{image.get('caption') or image.get('query')}")
        target_base = output_dir / stem

        if dry_run:
            relative_path = display_path(target_base.with_suffix(".jpg"), base_dir)
            populate_image_metadata(image, result, relative_path)
            continue

        image_url = result.get("url") or result.get("thumbnail")
        response = requests.get(image_url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
        response.raise_for_status()
        ext = infer_extension(image_url, response.headers.get("Content-Type"))
        final_path = target_base.with_suffix(ext)
        final_path.parent.mkdir(parents=True, exist_ok=True)
        final_path.write_bytes(response.content)
        relative_path = display_path(final_path, base_dir)
        populate_image_metadata(image, result, relative_path)

    return payload


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch online images for solution JSON.")
    parser.add_argument("input_json", help="Path to solution JSON")
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Directory to store downloaded images. Default: <json-dir>/generated-images",
    )
    parser.add_argument("--page-size", type=int, default=8, help="Search result count to inspect")
    parser.add_argument("--license", default=DEFAULT_LICENSE, help="Openverse license filter")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout in seconds")
    parser.add_argument("--dry-run", action="store_true", help="Populate metadata without network download")
    parser.add_argument("--no-only-missing", action="store_true", help="Re-fetch even if path already exists")
    return parser.parse_args(argv[1:])


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    input_path = Path(args.input_json)
    payload = load_payload(input_path)
    output_dir = Path(args.output_dir) if args.output_dir else input_path.parent / "generated-images"

    payload = fetch_images_for_payload(
        payload=payload,
        payload_path=input_path,
        output_dir=output_dir,
        page_size=args.page_size,
        license_filter=args.license,
        timeout=args.timeout,
        only_missing=not args.no_only_missing,
        dry_run=args.dry_run,
    )
    save_payload(input_path, payload)
    print(f"Updated JSON with image metadata: {input_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
