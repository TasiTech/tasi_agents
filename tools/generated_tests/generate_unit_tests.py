#!/usr/bin/env python3
from __future__ import annotations

import argparse
import ast
import re
from pathlib import Path
from typing import Any, Iterable

DEFAULT_EXCLUDES = [
    "agent/mcps",
    "__pycache__",
    ".venv",
]

_MISSING = object()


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


def to_module_path(src_rel_file: Path) -> str:
    without_suffix = src_rel_file.with_suffix("")
    return ".".join(without_suffix.parts)


def extract_top_level_symbols(source_file: Path) -> list[str]:
    source_text = source_file.read_text(encoding="utf-8")
    tree = ast.parse(source_text)
    symbols: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            symbols.append(node.name)
    return symbols


def _expr_to_str(node: ast.AST | None) -> str:
    if node is None:
        return "None"
    return ast.unparse(node).replace("\n", " ").strip()


def _format_arg(arg: ast.arg, default: Any = _MISSING) -> str:
    text = arg.arg
    if arg.annotation is not None:
        text += f": {_expr_to_str(arg.annotation)}"
    if default is not _MISSING:
        text += f" = {_expr_to_str(default)}"
    return text


def _build_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = node.args
    params: list[str] = []

    positional = [*args.posonlyargs, *args.args]
    defaults = [_MISSING] * (len(positional) - len(args.defaults)) + list(args.defaults)

    for index, arg in enumerate(positional):
        params.append(_format_arg(arg, defaults[index]))
        if args.posonlyargs and index == len(args.posonlyargs) - 1:
            params.append("/")

    if args.vararg is not None:
        params.append(f"*{_format_arg(args.vararg)}")
    elif args.kwonlyargs:
        params.append("*")

    for kwarg, kwdefault in zip(args.kwonlyargs, args.kw_defaults):
        if kwdefault is None:
            params.append(_format_arg(kwarg))
        else:
            params.append(_format_arg(kwarg, kwdefault))

    if args.kwarg is not None:
        params.append(f"**{_format_arg(args.kwarg)}")

    returns = ""
    if node.returns is not None:
        returns = f" -> {_expr_to_str(node.returns)}"
    return f"({', '.join(params)}){returns}"


def _collect_functions_from_body(
    body: list[ast.stmt],
    *,
    prefix: str = "",
    functions: list[dict[str, Any]],
) -> None:
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            qualname = f"{prefix}.{node.name}" if prefix else node.name
            functions.append(
                {
                    "qualname": qualname,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "signature": _build_signature(node),
                }
            )
            continue

        if isinstance(node, ast.ClassDef):
            class_prefix = f"{prefix}.{node.name}" if prefix else node.name
            _collect_functions_from_body(node.body, prefix=class_prefix, functions=functions)


def extract_function_snapshots(source_file: Path) -> list[dict[str, Any]]:
    source_text = source_file.read_text(encoding="utf-8")
    tree = ast.parse(source_text)
    functions: list[dict[str, Any]] = []
    _collect_functions_from_body(tree.body, functions=functions)
    occurrences: dict[str, int] = {}
    for item in functions:
        qualname = str(item["qualname"])
        occurrences[qualname] = occurrences.get(qualname, 0) + 1
        item["occurrence"] = occurrences[qualname]
    return functions


def _safe_test_name(value: str) -> str:
    return re.sub(r"[^0-9A-Za-z_]+", "_", value).strip("_").lower() or "unknown"


def _safe_segment(value: str) -> str:
    cleaned = re.sub(r"[^0-9A-Za-z_]+", "_", value).strip("_").lower()
    if not cleaned:
        cleaned = "segment"
    if cleaned[0].isdigit():
        cleaned = f"n_{cleaned}"
    return cleaned


def _safe_test_relative_path(src_rel_inside_src: Path) -> Path:
    safe_parts = [_safe_segment(part) for part in src_rel_inside_src.parts]
    return Path(*safe_parts)


def _ensure_package_tree(target_parent: Path, out_dir: Path) -> None:
    current = target_parent
    while True:
        current.mkdir(parents=True, exist_ok=True)
        (current / "__init__.py").touch()
        if current == out_dir:
            break
        if out_dir not in current.parents:
            break
        current = current.parent


def build_test_content(
    *,
    module_path: str,
    source_rel: str,
    symbols: list[str],
    functions: list[dict[str, Any]],
) -> str:
    symbols_repr = repr(symbols)
    function_snapshots = repr(functions)
    per_function_tests: list[str] = []
    for index, function_info in enumerate(functions, start=1):
        qualname = str(function_info["qualname"])
        safe_name = _safe_test_name(qualname)
        per_function_tests.append(
            f"""
def test_function_snapshot__{index:04d}_{safe_name}() -> None:
    assert_function_snapshot(SOURCE_FILE, {qualname!r}, {function_info!r})


def test_behavior_positive_1__{index:04d}_{safe_name}() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {function_info!r}, variant=1)


def test_behavior_positive_2__{index:04d}_{safe_name}() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {function_info!r}, variant=2)


def test_behavior_negative_1__{index:04d}_{safe_name}() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {function_info!r}, variant=1)


def test_behavior_negative_2__{index:04d}_{safe_name}() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {function_info!r}, variant=2)
""".rstrip()
        )

    per_function_text = "\n\n".join(per_function_tests)
    if not per_function_text:
        per_function_text = """
def test_no_functions_in_source() -> None:
    assert_function_count_snapshot(SOURCE_FILE, 0)
""".strip()

    return f'''from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "{module_path}"
SOURCE_FILE = "{source_rel}"
EXPECTED_TOP_LEVEL_SYMBOLS = {symbols_repr}
EXPECTED_FUNCTION_SNAPSHOTS = {function_snapshots}


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)


{per_function_text}
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate unit test skeletons for source files.")
    parser.add_argument("--project-root", default=".", help="Project root path")
    parser.add_argument("--src-dir", default="src", help="Source directory")
    parser.add_argument("--out-dir", default="test/unit_generated", help="Output test directory")
    parser.add_argument("--clean", action="store_true", help="Remove existing generated tests before writing")
    parser.add_argument("--exclude", action="append", default=[], help="Relative directory prefix to exclude")
    parser.add_argument("--include-all", action="store_true", help="Include all source files without default excludes")
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    src_dir = (project_root / args.src_dir).resolve()
    out_dir = (project_root / args.out_dir).resolve()

    excludes = [*args.exclude] if args.include_all else [*DEFAULT_EXCLUDES, *args.exclude]

    if not src_dir.exists():
        raise SystemExit(f"Source directory not found: {src_dir}")

    if args.clean and out_dir.exists():
        for path in sorted(out_dir.rglob("*.py")):
            if path.name in {"_helpers.py", "__init__.py"}:
                continue
            path.unlink()

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "__init__.py").touch()

    generated = 0
    for src_file in sorted(src_dir.rglob("*.py")):
        if src_file.name == "__init__.py":
            continue

        src_rel = src_file.relative_to(project_root)
        src_rel_inside_src = src_file.relative_to(src_dir)

        if should_exclude(src_rel_inside_src, excludes):
            continue

        module_path = to_module_path(src_rel)
        symbols = extract_top_level_symbols(src_file)
        function_snapshots = extract_function_snapshots(src_file)

        safe_rel = _safe_test_relative_path(src_rel_inside_src)
        target_parent = out_dir / safe_rel.parent
        _ensure_package_tree(target_parent, out_dir)

        stem = _safe_segment(src_file.stem)
        test_name = f"test_{stem}.py"

        test_path = target_parent / test_name
        content = build_test_content(
            module_path=module_path,
            source_rel=normalize_rel(src_rel),
            symbols=symbols,
            functions=function_snapshots,
        )
        test_path.write_text(content, encoding="utf-8", newline="\n")
        generated += 1

    print(f"Generated {generated} python test files under {out_dir}")


if __name__ == "__main__":
    main()
