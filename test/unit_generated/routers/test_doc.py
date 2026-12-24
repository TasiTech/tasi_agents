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

MODULE_PATH = "src.routers.doc"
SOURCE_FILE = "src/routers/doc.py"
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


def _load_doc_router_module(monkeypatch: pytest.MonkeyPatch):
    doc_api_stub = ModuleType("src.api.sys_api.doc_api")

    async def upload_doc(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def doc_list(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def doc_info(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def delete_doc(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    doc_api_stub.upload_doc = upload_doc
    doc_api_stub.doc_list = doc_list
    doc_api_stub.doc_info = doc_info
    doc_api_stub.delete_doc = delete_doc

    monkeypatch.setitem(sys.modules, "src.api.sys_api.doc_api", doc_api_stub)
    sys.modules.pop(MODULE_PATH, None)
    module = importlib.import_module(MODULE_PATH)
    # Register this key under monkeypatch so teardown can safely restore it.
    monkeypatch.setitem(sys.modules, MODULE_PATH, module)
    return module, doc_api_stub


def _find_route(router, path: str):
    for route in router.routes:
        if getattr(route, "path", None) == path:
            return route
    return None


@pytest.mark.parametrize(
    ("path", "method", "endpoint_name", "tags", "summary"),
    [
        ("/upload_doc", "POST", "upload_doc", ["upload doc and process"], "upload doc and split chunks save into knowledge base"),
        ("/doc_info", "GET", "doc_info", ["get doc info"], "get doc info"),
        ("/doc_list", "GET", "doc_list", ["list docs"], "list docs of knowledge base"),
        ("/delete_doc", "DELETE", "delete_doc", ["delete doc"], "delete doc by doc id"),
    ],
)
def test_doc_router_route_registration_positive(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    method: str,
    endpoint_name: str,
    tags: list[str],
    summary: str,
) -> None:
    module, stub = _load_doc_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert method in route.methods
    assert route.endpoint is getattr(stub, endpoint_name)
    assert route.tags == tags
    assert route.summary == summary


@pytest.mark.parametrize(
    ("path", "disallowed_method"),
    [
        ("/upload_doc", "GET"),
        ("/doc_info", "POST"),
        ("/doc_list", "DELETE"),
        ("/delete_doc", "GET"),
    ],
)
def test_doc_router_route_registration_negative_disallowed_method(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    disallowed_method: str,
) -> None:
    module, _ = _load_doc_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert disallowed_method not in route.methods
