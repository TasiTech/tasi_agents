import re
from pathlib import Path

from fastapi.routing import APIRoute, APIWebSocketRoute

from src.app import app


DOC_ROUTE_RE = re.compile(r"^(?:### |-[ ]+)`(GET|POST|PUT|DELETE|PATCH|WS|WebSocket)\s+([^`]+)`", re.MULTILINE)


def _collect_api_routes() -> set[tuple[str, str]]:
    routes: set[tuple[str, str]] = set()
    for path, methods in app.openapi()["paths"].items():
        for method in methods:
            routes.add((method.upper(), path))
    routes.update(("WS", path) for path, route in iter_api_routes(app.router.routes) if isinstance(route, APIWebSocketRoute))
    return routes


def iter_api_routes(routes, prefix: str = ""):
    for route in routes:
        if isinstance(route, (APIRoute, APIWebSocketRoute)):
            yield f"{prefix}{route.path}", route
            continue

        original_router = getattr(route, "original_router", None)
        include_context = getattr(route, "include_context", None)
        if original_router is None or include_context is None:
            continue

        child_prefix = f"{prefix}{getattr(include_context, 'prefix', '')}"
        yield from iter_api_routes(original_router.routes, child_prefix)


def _documented_routes(path: str) -> set[tuple[str, str]]:
    text = Path(path).read_text(encoding="utf-8")
    documented: set[tuple[str, str]] = set()
    for method, route_path in DOC_ROUTE_RE.findall(text):
        normalized_method = "WS" if method in {"WS", "WebSocket"} else method
        documented.add((normalized_method, route_path.strip()))
    return documented


def test_api_docs_list_all_current_routes() -> None:
    actual_routes = _collect_api_routes()
    for doc_path in ("docs/api.md", "docs/api_en.md"):
        documented_routes = _documented_routes(doc_path)
        missing = sorted(actual_routes - documented_routes)
        stale = sorted(documented_routes - actual_routes)
        assert not missing and not stale, (
            f"{doc_path}\nUndocumented: {missing}\nStale: {stale}"
        )
