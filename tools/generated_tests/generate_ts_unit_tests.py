#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable

DEFAULT_EXCLUDES = [
    "agent/mcps",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".venv",
]

TS_FILE_SUFFIXES = (".ts", ".tsx")

FUNCTION_PATTERNS = [
    re.compile(
        r"^\s*(?:export\s+default\s+|export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(",
        re.MULTILINE,
    ),
    re.compile(
        r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^=]*?\)\s*=>|[A-Za-z_$][\w$]*\s*=>|function\s*\()",
        re.MULTILINE,
    ),
]


def normalize_rel(path: Path) -> str:
    return path.as_posix().lstrip("./")


def should_exclude(rel_path: Path, excludes: Iterable[str]) -> bool:
    rel = normalize_rel(rel_path)
    for pattern in excludes:
        normalized = pattern.strip().replace("\\", "/").strip("/")
        if not normalized:
            continue
        if rel == normalized or rel.startswith(f"{normalized}/"):
            return True
        if f"/{normalized}/" in f"/{rel}/":
            return True
    return False


def extract_ts_function_names(source_text: str) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for pattern in FUNCTION_PATTERNS:
        for match in pattern.finditer(source_text):
            name = match.group(1)
            if name not in seen:
                seen.add(name)
                names.append(name)
    names.sort()
    return names


def _escape_js(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _safe_test_name(value: str) -> str:
    return re.sub(r"[^0-9A-Za-z_]+", "_", value).strip("_").lower() or "unknown"


def build_ts_test_content(*, source_rel: str, expected_functions: list[str]) -> str:
    expected_repr = "[" + ", ".join(f'"{_escape_js(name)}"' for name in expected_functions) + "]"
    per_function_tests: list[str] = []
    for index, name in enumerate(expected_functions, start=1):
        per_function_tests.append(
            f"""
  it("function exists #{index:04d}: {_escape_js(name)}", () => {{
    const actual = extractFunctionNames(readSource());
    expect(actual).toContain("{_escape_js(name)}");
  }});""".rstrip()
        )
    function_tests_text = "\n".join(per_function_tests)

    return f"""import {{ describe, expect, it }} from "vitest";
import {{ readFileSync }} from "node:fs";
import {{ resolve }} from "node:path";

const SOURCE_FILE = "{_escape_js(source_rel)}";
const EXPECTED_FUNCTIONS = {expected_repr};

function readSource(): string {{
  const projectRoot = process.env.PROJECT_ROOT;
  if (!projectRoot) {{
    throw new Error("Missing env PROJECT_ROOT");
  }}
  return readFileSync(resolve(projectRoot, SOURCE_FILE), "utf-8");
}}

function extractFunctionNames(source: string): string[] {{
  const patterns = [
    /^\\s*(?:export\\s+default\\s+|export\\s+)?(?:async\\s+)?function\\s+([A-Za-z_$][\\w$]*)\\s*\\(/gm,
    /^\\s*(?:export\\s+)?(?:const|let|var)\\s+([A-Za-z_$][\\w$]*)\\s*=\\s*(?:async\\s*)?(?:\\([^=]*?\\)\\s*=>|[A-Za-z_$][\\w$]*\\s*=>|function\\s*\\()/gm,
  ];
  const names = new Set<string>();
  for (const pattern of patterns) {{
    let match: RegExpExecArray | null = null;
    while ((match = pattern.exec(source)) !== null) {{
      names.add(match[1]);
    }}
  }}
  return [...names].sort();
}}

describe(SOURCE_FILE, () => {{
  it("source is readable", () => {{
    const source = readSource();
    expect(source.length).toBeGreaterThan(0);
  }});

  it("function snapshot matches", () => {{
    const actual = extractFunctionNames(readSource());
    expect(actual).toEqual(EXPECTED_FUNCTIONS);
  }});
{function_tests_text}
}});
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate TypeScript unit test skeletons for source files.")
    parser.add_argument("--project-root", default=".", help="Project root path")
    parser.add_argument("--src-dir", default="src", help="Source directory")
    parser.add_argument("--out-dir", default="test/ts_unit_generated", help="Output TypeScript test directory")
    parser.add_argument("--clean", action="store_true", help="Remove existing generated tests before writing")
    parser.add_argument("--exclude", action="append", default=[], help="Relative directory prefix to exclude")
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    src_dir = (project_root / args.src_dir).resolve()
    out_dir = (project_root / args.out_dir).resolve()
    excludes = [*DEFAULT_EXCLUDES, *args.exclude]

    if not src_dir.exists():
        raise SystemExit(f"Source directory not found: {src_dir}")

    if args.clean and out_dir.exists():
        for path in sorted(out_dir.rglob("*.test.ts")):
            path.unlink()

    out_dir.mkdir(parents=True, exist_ok=True)

    generated = 0
    for src_file in sorted(src_dir.rglob("*")):
        try:
            is_file = src_file.is_file()
        except OSError:
            continue
        if not is_file or src_file.suffix not in TS_FILE_SUFFIXES:
            continue

        src_rel = src_file.relative_to(project_root)
        src_rel_inside_src = src_file.relative_to(src_dir)

        if should_exclude(src_rel_inside_src, excludes):
            continue

        try:
            source_text = src_file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        functions = extract_ts_function_names(source_text)

        target_parent = out_dir / src_rel_inside_src.parent
        target_parent.mkdir(parents=True, exist_ok=True)
        stem_safe = _safe_test_name(src_file.stem)
        test_name = f"test_{stem_safe}.test.ts"
        test_path = target_parent / test_name
        content = build_ts_test_content(source_rel=normalize_rel(src_rel), expected_functions=functions)
        test_path.write_text(content, encoding="utf-8", newline="\n")
        generated += 1

    print(f"Generated {generated} TypeScript test files under {out_dir}")


if __name__ == "__main__":
    main()
