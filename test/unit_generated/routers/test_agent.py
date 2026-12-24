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

MODULE_PATH = "src.routers.agent"
SOURCE_FILE = "src/routers/agent.py"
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


def _load_agent_router_module(monkeypatch: pytest.MonkeyPatch):
    api_stub = ModuleType("src.api")

    async def get_agents_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def create_agents_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def update_agents_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def delete_agents_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def generate_workflow_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_agent_settings_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def update_agent_settings_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_mcps_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_tools_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def update_mcp_configs_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def get_skills_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def delete_skills_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    async def upload_skills_api(*args, **kwargs):
        _ = args, kwargs
        return {"ok": True}

    api_stub.get_agents_api = get_agents_api
    api_stub.create_agents_api = create_agents_api
    api_stub.update_agents_api = update_agents_api
    api_stub.delete_agents_api = delete_agents_api
    api_stub.generate_workflow_api = generate_workflow_api
    api_stub.get_agent_settings_api = get_agent_settings_api
    api_stub.update_agent_settings_api = update_agent_settings_api
    api_stub.get_mcps_api = get_mcps_api
    api_stub.get_tools_api = get_tools_api
    api_stub.update_mcp_configs_api = update_mcp_configs_api
    api_stub.get_skills_api = get_skills_api
    api_stub.delete_skills_api = delete_skills_api
    api_stub.upload_skills_api = upload_skills_api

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
        ("/get_agents", "GET", "get_agents_api"),
        ("/create_agents", "POST", "create_agents_api"),
        ("/update_agents", "PUT", "update_agents_api"),
        ("/delete_agents", "DELETE", "delete_agents_api"),
        ("/generate_workflow", "POST", "generate_workflow_api"),
        ("/get_agent_settings", "GET", "get_agent_settings_api"),
        ("/update_agent_settings", "PUT", "update_agent_settings_api"),
        ("/get_mcps", "GET", "get_mcps_api"),
        ("/get_tools", "GET", "get_tools_api"),
        ("/update_mcp_configs", "PUT", "update_mcp_configs_api"),
        ("/get_skills", "GET", "get_skills_api"),
        ("/delete_skills", "DELETE", "delete_skills_api"),
        ("/upload_skills", "POST", "upload_skills_api"),
    ],
)
def test_agent_router_route_registration_positive(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    method: str,
    endpoint_name: str,
) -> None:
    module, api_stub = _load_agent_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert method in route.methods
    assert route.endpoint is getattr(api_stub, endpoint_name)


@pytest.mark.parametrize(
    ("path", "disallowed_method"),
    [
        ("/get_agents", "POST"),
        ("/create_agents", "GET"),
        ("/update_agents", "POST"),
        ("/delete_agents", "GET"),
        ("/generate_workflow", "GET"),
        ("/get_agent_settings", "POST"),
        ("/update_agent_settings", "GET"),
        ("/get_mcps", "POST"),
        ("/get_tools", "POST"),
        ("/update_mcp_configs", "GET"),
        ("/get_skills", "POST"),
        ("/delete_skills", "GET"),
        ("/upload_skills", "GET"),
    ],
)
def test_agent_router_route_registration_negative_disallowed_method(
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    disallowed_method: str,
) -> None:
    module, _ = _load_agent_router_module(monkeypatch)
    route = _find_route(module.router, path)
    assert route is not None
    assert disallowed_method not in route.methods
