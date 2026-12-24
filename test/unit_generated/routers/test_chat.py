from __future__ import annotations

import importlib
import sys
from types import ModuleType

import pytest
from fastapi.routing import APIRoute, APIWebSocketRoute

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.routers.chat"
SOURCE_FILE = "src/routers/chat.py"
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


def _load_chat_router_module(monkeypatch: pytest.MonkeyPatch):
    api_stub = ModuleType("src.api")

    async def interact_chat_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def bi_streaming_chat_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    api_stub.interact_chat_api = interact_chat_api
    api_stub.bi_streaming_chat_api = bi_streaming_chat_api

    monkeypatch.setitem(sys.modules, "src.api", api_stub)
    sys.modules.pop(MODULE_PATH, None)
    module = importlib.import_module(MODULE_PATH)
    monkeypatch.setitem(sys.modules, MODULE_PATH, module)
    return module, api_stub


def _find_route(router, path: str):
    for route in router.routes:
        if getattr(route, "path", None) == path:
            return route
    return None


def test_chat_router_interact_route_positive(monkeypatch: pytest.MonkeyPatch) -> None:
    module, api_stub = _load_chat_router_module(monkeypatch)
    route = _find_route(module.router, "/interact_chat")
    assert route is not None
    assert isinstance(route, APIRoute)
    assert "POST" in route.methods
    assert route.endpoint is api_stub.interact_chat_api


def test_chat_router_interact_route_negative_method(monkeypatch: pytest.MonkeyPatch) -> None:
    module, _ = _load_chat_router_module(monkeypatch)
    route = _find_route(module.router, "/interact_chat")
    assert route is not None
    assert "GET" not in route.methods


def test_chat_router_websocket_route_positive(monkeypatch: pytest.MonkeyPatch) -> None:
    module, api_stub = _load_chat_router_module(monkeypatch)
    route = _find_route(module.router, "/bi_streaming_chat")
    assert route is not None
    assert isinstance(route, APIWebSocketRoute)
    assert route.endpoint is api_stub.bi_streaming_chat_api


def test_chat_router_websocket_route_negative_not_http_route(monkeypatch: pytest.MonkeyPatch) -> None:
    module, _ = _load_chat_router_module(monkeypatch)
    route = _find_route(module.router, "/bi_streaming_chat")
    assert route is not None
    assert not isinstance(route, APIRoute)
