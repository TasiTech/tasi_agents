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

MODULE_PATH = "src.routers.kb"
SOURCE_FILE = "src/routers/kb.py"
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


def _load_kb_router_module(monkeypatch: pytest.MonkeyPatch):
    kb_api_stub = ModuleType("src.api.sys_api.kb_api")

    async def knowledge_create(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_list(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_add(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_kb_docs(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_tasks_info(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_delete_doc(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_retrieval(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_snapshot(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_delete_kb(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def knowledge_retrieval_picture(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    kb_api_stub.knowledge_create = knowledge_create
    kb_api_stub.knowledge_list = knowledge_list
    kb_api_stub.knowledge_add = knowledge_add
    kb_api_stub.knowledge_kb_docs = knowledge_kb_docs
    kb_api_stub.knowledge_tasks_info = knowledge_tasks_info
    kb_api_stub.knowledge_delete_doc = knowledge_delete_doc
    kb_api_stub.knowledge_retrieval = knowledge_retrieval
    kb_api_stub.knowledge_snapshot = knowledge_snapshot
    kb_api_stub.knowledge_delete_kb = knowledge_delete_kb
    kb_api_stub.knowledge_retrieval_picture = knowledge_retrieval_picture

    monkeypatch.setitem(sys.modules, "src.api.sys_api.kb_api", kb_api_stub)
    sys.modules.pop(MODULE_PATH, None)
    module = importlib.import_module(MODULE_PATH)
    monkeypatch.setitem(sys.modules, MODULE_PATH, module)
    return module, kb_api_stub


def _find_route(router, path: str):
    for route in router.routes:
        if getattr(route, "path", None) == path:
            return route
    return None


@pytest.mark.parametrize(
    ("path", "method", "endpoint_name", "tag"),
    [
        ("/knowledge_create", "POST", "knowledge_create", "Knowledge Base Management"),
        ("/knowledge_list", "GET", "knowledge_list", "Knowledge Base Management"),
        ("/knowledge_kb_docs", "GET", "knowledge_kb_docs", "Knowledge Base Management"),
        ("/knowledge_add", "POST", "knowledge_add", "Knowledge Base Management"),
        ("/knowledge_tasks_info", "POST", "knowledge_tasks_info", "Knowledge Base Management"),
        ("/knowledge_delete_doc", "DELETE", "knowledge_delete_doc", "Knowledge Base Management"),
        ("/knowledge_retrieval", "POST", "knowledge_retrieval", "Knowledge Base retrieval"),
        ("/knowledge_snapshot", "POST", "knowledge_snapshot", "Knowledge Base index snapshot"),
        ("/knowledge_delete_kb", "DELETE", "knowledge_delete_kb", "Knowledge Base delete kb"),
        ("/knowledge_retrieval_picture", "POST", "knowledge_retrieval_picture", "Knowledge Base picture retrieval"),
    ],
)
def test_kb_router_route_registration_positive(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    method: str,
    endpoint_name: str,
    tag: str,
) -> None:
    module, kb_api_stub = _load_kb_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert method in route.methods
    assert route.endpoint is getattr(kb_api_stub, endpoint_name)
    assert route.tags == [tag]


@pytest.mark.parametrize(
    ("path", "disallowed_method"),
    [
        ("/knowledge_create", "GET"),
        ("/knowledge_list", "POST"),
        ("/knowledge_kb_docs", "POST"),
        ("/knowledge_add", "GET"),
        ("/knowledge_tasks_info", "GET"),
        ("/knowledge_delete_doc", "POST"),
        ("/knowledge_retrieval", "GET"),
        ("/knowledge_snapshot", "GET"),
        ("/knowledge_delete_kb", "GET"),
        ("/knowledge_retrieval_picture", "GET"),
    ],
)
def test_kb_router_route_registration_negative_disallowed_method(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    disallowed_method: str,
) -> None:
    module, _ = _load_kb_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert disallowed_method not in route.methods
