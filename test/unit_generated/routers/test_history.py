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

MODULE_PATH = "src.routers.history"
SOURCE_FILE = "src/routers/history.py"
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


def _load_history_router_module(monkeypatch: pytest.MonkeyPatch):
    api_stub = ModuleType("src.api")

    async def append_history_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_history_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_history_sessions_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def delete_history_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    api_stub.append_history_api = append_history_api
    api_stub.get_history_api = get_history_api
    api_stub.get_history_sessions_api = get_history_sessions_api
    api_stub.delete_history_api = delete_history_api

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


@pytest.mark.parametrize(
    ("path", "method", "endpoint_name"),
    [
        ("/append", "POST", "append_history_api"),
        ("/records", "GET", "get_history_api"),
        ("/sessions", "GET", "get_history_sessions_api"),
        ("/delete", "DELETE", "delete_history_api"),
    ],
)
def test_history_router_route_registration_positive(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    method: str,
    endpoint_name: str,
) -> None:
    module, api_stub = _load_history_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert method in route.methods
    assert route.endpoint is getattr(api_stub, endpoint_name)


@pytest.mark.parametrize(
    ("path", "disallowed_method"),
    [
        ("/append", "GET"),
        ("/records", "POST"),
        ("/sessions", "POST"),
        ("/delete", "GET"),
    ],
)
def test_history_router_route_registration_negative_disallowed_method(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    disallowed_method: str,
) -> None:
    module, _ = _load_history_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert disallowed_method not in route.methods
