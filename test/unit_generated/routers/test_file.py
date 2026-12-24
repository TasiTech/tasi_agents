from __future__ import annotations

import importlib
import sys
from types import ModuleType

import pytest

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.routers.file"
SOURCE_FILE = "src/routers/file.py"
EXPECTED_TOP_LEVEL_SYMBOLS = []
EXPECTED_FUNCTION_SNAPSHOTS = []


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)


def test_no_functions_in_source() -> None:
    assert_function_count_snapshot(SOURCE_FILE, 0)


def _load_file_router_module(monkeypatch: pytest.MonkeyPatch):
    file_api_stub = ModuleType("src.api.sys_api.file_api")

    async def download_file_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def render_file_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def list_workspace_files_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    file_api_stub.download_file_api = download_file_api
    file_api_stub.render_file_api = render_file_api
    file_api_stub.list_workspace_files_api = list_workspace_files_api

    monkeypatch.setitem(sys.modules, "src.api.sys_api.file_api", file_api_stub)
    sys.modules.pop(MODULE_PATH, None)
    module = importlib.import_module(MODULE_PATH)
    monkeypatch.setitem(sys.modules, MODULE_PATH, module)
    return module, file_api_stub


def _find_route(router, path: str):
    for route in router.routes:
        if getattr(route, "path", None) == path:
            return route
    return None


@pytest.mark.parametrize(
    ("path", "method", "endpoint_name", "tags", "summary"),
    [
        ("/download", "GET", "download_file_api", ["download file"], "download a workspace or document file"),
        ("/render", "GET", "render_file_api", ["render file"], "render a workspace or document file inline"),
        ("/list", "GET", "list_workspace_files_api", ["list workspace files"], "list renderable workspace files"),
    ],
)
def test_file_router_route_registration_positive(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    method: str,
    endpoint_name: str,
    tags: list[str],
    summary: str,
) -> None:
    module, file_api_stub = _load_file_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert method in route.methods
    assert route.endpoint is getattr(file_api_stub, endpoint_name)
    assert route.tags == tags
    assert route.summary == summary


@pytest.mark.parametrize(
    ("path", "disallowed_method"),
    [
        ("/download", "POST"),
        ("/render", "POST"),
        ("/list", "DELETE"),
    ],
)
def test_file_router_route_registration_negative_disallowed_method(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    disallowed_method: str,
) -> None:
    module, _ = _load_file_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert disallowed_method not in route.methods
