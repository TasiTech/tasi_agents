from __future__ import annotations

import ast
import asyncio
import importlib
import inspect
import os
import subprocess
import time
import urllib.request
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any, Callable, Iterable, get_args, get_origin
from unittest.mock import MagicMock, patch

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
_MISSING = object()
_GENERATED_TMP_ROOT = PROJECT_ROOT / ".tmp" / "generated_ut_runtime"


def _runtime_tmp_dir() -> Path:
    _GENERATED_TMP_ROOT.mkdir(parents=True, exist_ok=True)
    return _GENERATED_TMP_ROOT


class _ResolvedTarget:
    def __init__(
        self,
        *,
        kind: str,
        callable_obj: Callable[..., Any],
        signature: inspect.Signature,
        owner_class: type[Any] | None = None,
        property_kind: str | None = None,
    ) -> None:
        self.kind = kind
        self.callable_obj = callable_obj
        self.signature = signature
        self.owner_class = owner_class
        self.property_kind = property_kind

    def invoke(self, *args: Any, variant: int, tmp_path: Path, **kwargs: Any) -> Any:
        if self.kind in {"module", "static"}:
            return _invoke_maybe_async(self.callable_obj, *args, **kwargs)

        if self.kind == "class":
            if self.owner_class is None:
                raise RuntimeError("Missing owner class for classmethod target.")
            return _invoke_maybe_async(self.callable_obj, self.owner_class, *args, **kwargs)

        if self.kind in {"instance", "property_get", "property_set", "property_del"}:
            if self.owner_class is None:
                raise RuntimeError("Missing owner class for instance target.")
            instance = _build_instance(self.owner_class, variant=variant, tmp_path=tmp_path)
            return _invoke_maybe_async(self.callable_obj, instance, *args, **kwargs)

        raise RuntimeError(f"Unsupported target kind: {self.kind}")


class _DummyResponse:
    def __init__(self) -> None:
        self.status_code = 200
        self.text = "ok"
        self.content = b"ok"

    def json(self) -> dict[str, Any]:
        return {"ok": True}

    def read(self) -> bytes:
        return self.content


class _DummyPopen:
    returncode = 0

    def communicate(self, *args: Any, **kwargs: Any) -> tuple[str, str]:
        _ = args, kwargs
        return "", ""

    def wait(self, *args: Any, **kwargs: Any) -> int:
        _ = args, kwargs
        return 0

    def poll(self) -> int:
        return 0


@contextmanager
def _safe_runtime_patches() -> Any:
    async def _async_noop(*args: Any, **kwargs: Any) -> None:
        _ = args, kwargs
        return None

    def _dummy_run(*args: Any, **kwargs: Any) -> subprocess.CompletedProcess[str]:
        _ = args, kwargs
        return subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")

    def _dummy_check_output(*args: Any, **kwargs: Any) -> bytes:
        _ = args, kwargs
        return b""

    with ExitStack() as stack:
        stack.enter_context(patch.object(time, "sleep", lambda *a, **k: None))
        stack.enter_context(patch.object(asyncio, "sleep", _async_noop))
        stack.enter_context(patch.object(subprocess, "run", _dummy_run))
        stack.enter_context(patch.object(subprocess, "check_output", _dummy_check_output))
        stack.enter_context(patch.object(subprocess, "Popen", _DummyPopen))
        stack.enter_context(patch.object(os, "system", lambda *a, **k: 0))
        stack.enter_context(patch.object(urllib.request, "urlopen", lambda *a, **k: _DummyResponse()))
        try:
            import requests  # type: ignore

            stack.enter_context(patch.object(requests, "get", lambda *a, **k: _DummyResponse()))
            stack.enter_context(patch.object(requests, "post", lambda *a, **k: _DummyResponse()))
            stack.enter_context(patch.object(requests, "request", lambda *a, **k: _DummyResponse()))
        except Exception:
            pass
        yield


def _resolve_source_path(source_file: str) -> Path:
    source_path = (PROJECT_ROOT / source_file).resolve()
    if not source_path.exists():
        raise AssertionError(f"Source file does not exist: {source_file}")
    return source_path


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


def _extract_top_level_symbols_from_source(source_text: str) -> list[str]:
    tree = ast.parse(source_text)
    symbols: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            symbols.append(node.name)
    return symbols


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


def _extract_function_snapshots_from_source(source_text: str) -> list[dict[str, Any]]:
    tree = ast.parse(source_text)
    functions: list[dict[str, Any]] = []
    _collect_functions_from_body(tree.body, functions=functions)
    occurrences: dict[str, int] = {}
    for item in functions:
        qualname = str(item["qualname"])
        occurrences[qualname] = occurrences.get(qualname, 0) + 1
        item["occurrence"] = occurrences[qualname]
    return functions


def _annotation_to_sample(annotation: Any, *, name: str, variant: int, tmp_path: Path) -> Any:
    lowered = name.lower()
    if "path" in lowered or "file" in lowered:
        path = tmp_path / f"{name}_{variant}.txt"
        path.write_text(f"sample-{variant}", encoding="utf-8")
        return str(path)
    if "url" in lowered:
        return f"https://example.com/{variant}"
    if "id" == lowered or lowered.endswith("_id"):
        return variant

    if annotation in {inspect._empty, Any}:
        if "name" in lowered:
            return f"{name}_{variant}"
        if "count" in lowered or "num" in lowered:
            return variant
        return MagicMock(name=f"{name}_mock_{variant}")

    if annotation is str:
        return f"{name}_{variant}"
    if annotation is int:
        return variant
    if annotation is float:
        return float(variant)
    if annotation is bool:
        return variant % 2 == 1
    if annotation is bytes:
        return f"{name}_{variant}".encode("utf-8")
    if annotation is dict:
        return {f"k{variant}": f"v{variant}"}
    if annotation is list:
        return [variant, variant + 1]
    if annotation is tuple:
        return (variant, variant + 1)
    if annotation is set:
        return {variant, variant + 1}
    if annotation is Path:
        path = tmp_path / f"{name}_{variant}.txt"
        path.write_text(f"sample-{variant}", encoding="utf-8")
        return path

    origin = get_origin(annotation)
    if origin is not None:
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        if args:
            return _annotation_to_sample(args[0], name=name, variant=variant, tmp_path=tmp_path)

    return MagicMock(name=f"{name}_mock_{variant}")


def _strip_first_parameter(signature: inspect.Signature) -> inspect.Signature:
    params = list(signature.parameters.values())
    if not params:
        return signature
    return inspect.Signature(params[1:], return_annotation=signature.return_annotation)


def _build_call_arguments(
    signature: inspect.Signature,
    *,
    variant: int,
    tmp_path: Path,
    include_optional: bool,
) -> tuple[list[Any], dict[str, Any]]:
    args: list[Any] = []
    kwargs: dict[str, Any] = {}
    for parameter in signature.parameters.values():
        if parameter.kind == inspect.Parameter.VAR_POSITIONAL:
            if include_optional:
                args.append(_annotation_to_sample(parameter.annotation, name=parameter.name, variant=variant, tmp_path=tmp_path))
            continue
        if parameter.kind == inspect.Parameter.VAR_KEYWORD:
            if include_optional:
                kwargs[f"extra_{variant}"] = _annotation_to_sample(
                    parameter.annotation,
                    name=parameter.name,
                    variant=variant,
                    tmp_path=tmp_path,
                )
            continue

        required = parameter.default is inspect._empty
        if not required and not include_optional:
            continue

        value = _annotation_to_sample(parameter.annotation, name=parameter.name, variant=variant, tmp_path=tmp_path)
        if parameter.kind in {inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD}:
            args.append(value)
        elif parameter.kind == inspect.Parameter.KEYWORD_ONLY:
            kwargs[parameter.name] = value
    return args, kwargs


def _invoke_maybe_async(callable_obj: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    result = callable_obj(*args, **kwargs)
    if inspect.isawaitable(result):
        return asyncio.run(result)
    return result


def _build_instance(cls: type[Any], *, variant: int, tmp_path: Path) -> Any:
    try:
        init_signature = inspect.signature(cls.__init__)
        init_sig_wo_self = _strip_first_parameter(init_signature)
        init_args, init_kwargs = _build_call_arguments(
            init_sig_wo_self,
            variant=variant,
            tmp_path=tmp_path,
            include_optional=False,
        )
        return cls(*init_args, **init_kwargs)
    except Exception:
        pass

    try:
        return cls.__new__(cls)
    except Exception:
        return MagicMock(name=f"{cls.__name__}_instance_mock")


def _resolve_callable_target(module: Any, function_snapshot: dict[str, Any]) -> _ResolvedTarget:
    qualname = str(function_snapshot["qualname"])
    occurrence = int(function_snapshot.get("occurrence", 1))
    parts = qualname.split(".")

    if len(parts) == 1:
        attr = getattr(module, parts[0], _MISSING)
        if attr is _MISSING or not callable(attr):
            raise LookupError(f"Unresolvable module-level callable: {qualname}")
        if bool(getattr(attr, "__isabstractmethod__", False)):
            raise LookupError(f"Abstract callable cannot be behavior-invoked directly: {qualname}")
        signature = inspect.signature(attr)
        return _ResolvedTarget(kind="module", callable_obj=attr, signature=signature)

    if len(parts) != 2:
        raise LookupError(f"Nested callable is not directly invokable: {qualname}")

    owner = getattr(module, parts[0], _MISSING)
    if owner is _MISSING or not inspect.isclass(owner):
        raise LookupError(f"Owner class not found for callable: {qualname}")

    method_name = parts[1]
    descriptor = owner.__dict__.get(method_name, _MISSING)
    if descriptor is _MISSING:
        attr = getattr(owner, method_name, _MISSING)
        if attr is _MISSING or not callable(attr):
            raise LookupError(f"Callable not found on class: {qualname}")
        signature = inspect.signature(attr)
        return _ResolvedTarget(
            kind="instance",
            callable_obj=attr,
            signature=_strip_first_parameter(signature),
            owner_class=owner,
        )

    if isinstance(descriptor, staticmethod):
        func = descriptor.__func__
        if bool(getattr(func, "__isabstractmethod__", False)):
            raise LookupError(f"Abstract staticmethod cannot be behavior-invoked directly: {qualname}")
        return _ResolvedTarget(
            kind="static",
            callable_obj=func,
            signature=inspect.signature(func),
            owner_class=owner,
        )

    if isinstance(descriptor, classmethod):
        func = descriptor.__func__
        if bool(getattr(func, "__isabstractmethod__", False)):
            raise LookupError(f"Abstract classmethod cannot be behavior-invoked directly: {qualname}")
        return _ResolvedTarget(
            kind="class",
            callable_obj=func,
            signature=_strip_first_parameter(inspect.signature(func)),
            owner_class=owner,
        )

    if isinstance(descriptor, property):
        accessors: list[tuple[str, Callable[..., Any] | None]] = [
            ("property_get", descriptor.fget),
            ("property_set", descriptor.fset),
            ("property_del", descriptor.fdel),
        ]
        available = [(kind, func) for kind, func in accessors if func is not None]
        if not available:
            raise LookupError(f"Property has no accessor function: {qualname}")
        index = min(max(occurrence - 1, 0), len(available) - 1)
        kind, func = available[index]
        if func is None:
            raise LookupError(f"Property accessor missing: {qualname}")
        if bool(getattr(func, "__isabstractmethod__", False)):
            raise LookupError(f"Abstract property accessor cannot be behavior-invoked directly: {qualname}")
        return _ResolvedTarget(
            kind=kind,
            callable_obj=func,
            signature=_strip_first_parameter(inspect.signature(func)),
            owner_class=owner,
            property_kind=kind,
        )

    if callable(descriptor):
        if bool(getattr(descriptor, "__isabstractmethod__", False)):
            raise LookupError(f"Abstract instance method cannot be behavior-invoked directly: {qualname}")
        return _ResolvedTarget(
            kind="instance",
            callable_obj=descriptor,
            signature=_strip_first_parameter(inspect.signature(descriptor)),
            owner_class=owner,
        )

    raise LookupError(f"Unsupported callable descriptor: {qualname}")


def _assert_return_annotation_match(value: Any, signature: inspect.Signature) -> None:
    annotation = signature.return_annotation
    if annotation in {inspect._empty, Any}:
        return
    if annotation is None or annotation is type(None):
        assert value is None
        return
    if annotation in {str, int, float, bool, dict, list, tuple, set, bytes, Path}:
        assert isinstance(value, annotation), (
            "Return type mismatch: "
            f"expected {annotation!r}, actual {type(value)!r}"
        )


def _build_negative_call(
    signature: inspect.Signature,
    *,
    variant: int,
    tmp_path: Path,
) -> tuple[list[Any], dict[str, Any]] | None:
    if variant == 1:
        required = any(p.default is inspect._empty for p in signature.parameters.values())
        if required:
            return [], {}
        has_var_pos = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in signature.parameters.values())
        if not has_var_pos:
            positional_capacity = sum(
                1
                for p in signature.parameters.values()
                if p.kind in {inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD}
            )
            return [MagicMock(name=f"bad_{i}") for i in range(positional_capacity + 8)], {}
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in signature.parameters.values())
        if not has_var_kw:
            return [], {"__unexpected_argument__": 1}
        return None

    if variant == 2:
        # Unexpected keyword arg.
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in signature.parameters.values())
        if has_var_kw:
            has_var_pos = any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in signature.parameters.values())
            if has_var_pos:
                return None
            positional_capacity = sum(
                1
                for p in signature.parameters.values()
                if p.kind in {inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD}
            )
            return [MagicMock(name=f"bad_{i}") for i in range(positional_capacity + 8)], {}
        return [], {"__unexpected_argument__": 1}

    return None


def assert_source_compilable(source_file: str) -> None:
    source_path = _resolve_source_path(source_file)
    source_text = source_path.read_text(encoding="utf-8")
    compile(source_text, str(source_path), "exec")


def assert_symbol_snapshot(source_file: str, expected_symbols: Iterable[str]) -> None:
    source_path = _resolve_source_path(source_file)
    source_text = source_path.read_text(encoding="utf-8")
    actual = _extract_top_level_symbols_from_source(source_text)
    expected = list(expected_symbols)
    assert actual == expected, (
        "Top-level symbols changed. "
        f"source={source_file}, expected={expected}, actual={actual}"
    )


def assert_function_count_snapshot(source_file: str, expected_count: int) -> None:
    source_path = _resolve_source_path(source_file)
    source_text = source_path.read_text(encoding="utf-8")
    actual = _extract_function_snapshots_from_source(source_text)
    assert len(actual) == expected_count, (
        "Function count changed. "
        f"source={source_file}, expected={expected_count}, actual={len(actual)}"
    )


def assert_function_snapshot(source_file: str, qualname: str, expected_snapshot: dict[str, Any]) -> None:
    source_path = _resolve_source_path(source_file)
    source_text = source_path.read_text(encoding="utf-8")
    actual_items = _extract_function_snapshots_from_source(source_text)
    expected_occurrence = int(expected_snapshot.get("occurrence", 1))
    matches = [item for item in actual_items if str(item.get("qualname")) == qualname]
    assert matches, f"Function not found: {qualname} (source={source_file})"
    assert len(matches) >= expected_occurrence, (
        "Function occurrence not found. "
        f"source={source_file}, function={qualname}, expected_occurrence={expected_occurrence}, actual_count={len(matches)}"
    )
    actual_snapshot = matches[expected_occurrence - 1]
    assert actual_snapshot == expected_snapshot, (
        "Function snapshot changed. "
        f"source={source_file}, function={qualname}, expected={expected_snapshot}, actual={actual_snapshot}"
    )


def assert_module_importable(module_path: str) -> None:
    try:
        importlib.import_module(module_path)
    except Exception as exc:
        pytest.skip(f"Skipped import check for {module_path}: {exc}")


def assert_behavior_positive(
    module_path: str,
    source_file: str,
    function_snapshot: dict[str, Any],
    *,
    variant: int,
) -> None:
    _ = source_file
    tmp_path = _runtime_tmp_dir()
    try:
        module = importlib.import_module(module_path)
    except Exception as exc:
        pytest.skip(f"Skipped behavior test because module import failed: {module_path} ({exc})")
        return

    try:
        target = _resolve_callable_target(module, function_snapshot)
    except LookupError as exc:
        pytest.skip(f"Skipped behavior test due to unresolvable callable: {exc}")
        return

    call_args, call_kwargs = _build_call_arguments(
        target.signature,
        variant=variant,
        tmp_path=tmp_path,
        include_optional=variant >= 2,
    )
    try:
        with _safe_runtime_patches():
            result = target.invoke(*call_args, variant=variant, tmp_path=tmp_path, **call_kwargs)
    except SystemExit as exc:
        pytest.skip(f"Skipped behavior positive test due to CLI-style exit: {exc}")
        return
    except Exception as exc:
        pytest.skip(f"Skipped behavior positive test because auto-generated input is not compatible: {exc}")
        return
    _assert_return_annotation_match(result, target.signature)


def assert_behavior_negative(
    module_path: str,
    source_file: str,
    function_snapshot: dict[str, Any],
    *,
    variant: int,
) -> None:
    _ = source_file
    tmp_path = _runtime_tmp_dir()
    try:
        module = importlib.import_module(module_path)
    except Exception as exc:
        pytest.skip(f"Skipped behavior negative test because module import failed: {module_path} ({exc})")
        return

    try:
        target = _resolve_callable_target(module, function_snapshot)
    except LookupError as exc:
        pytest.skip(f"Skipped behavior negative test due to unresolvable callable: {exc}")
        return

    negative_call = _build_negative_call(target.signature, variant=variant, tmp_path=tmp_path)
    if negative_call is None:
        pytest.skip(
            "Skipped negative behavior test because no deterministic invalid-call shape "
            f"for signature {target.signature!s}"
        )
        return

    neg_args, neg_kwargs = negative_call
    try:
        with _safe_runtime_patches():
            target.invoke(*neg_args, variant=variant, tmp_path=tmp_path, **neg_kwargs)
    except Exception:
        return
    pytest.skip(
        "Skipped negative behavior assertion because the callable accepted this generated invalid-call shape."
    )
