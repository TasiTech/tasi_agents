#!/usr/bin/env python3
"""Build both DOCX and PPTX outputs from one solution JSON."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from build_solution_docx import build_docx
from build_solution_pptx import build_pptx
from fetch_openverse_images import fetch_images_for_payload
from solution_utils import load_payload, save_payload


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build DOCX and PPTX from one solution JSON.")
    parser.add_argument("input_json", help="Path to solution JSON")
    parser.add_argument("output_prefix", help="Output prefix, without extension")
    parser.add_argument("--fetch-images", action="store_true", help="Fetch missing online images before rendering")
    parser.add_argument(
        "--image-dir",
        default=None,
        help="Directory to store fetched images. Default: <json-dir>/generated-images",
    )
    return parser.parse_args(argv[1:])


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    input_path = Path(args.input_json)
    prefix = Path(args.output_prefix)
    docx_path = prefix.with_suffix(".docx")
    pptx_path = prefix.with_suffix(".pptx")

    if args.fetch_images:
        payload = load_payload(input_path)
        image_dir = Path(args.image_dir) if args.image_dir else input_path.parent / "generated-images"
        payload = fetch_images_for_payload(
            payload=payload,
            payload_path=input_path,
            output_dir=image_dir,
            page_size=8,
            license_filter="cc0,pdm",
            timeout=30,
            only_missing=True,
            dry_run=False,
        )
        save_payload(input_path, payload)

    build_docx(input_path, docx_path)
    build_pptx(input_path, pptx_path)

    print(f"Wrote DOCX: {docx_path}")
    print(f"Wrote PPTX: {pptx_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
