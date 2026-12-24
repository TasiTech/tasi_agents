from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path
import uuid


def _load_module():
    module_path = Path("resource/skills/tasi-travel/assets/map/app.py").resolve()
    spec = importlib.util.spec_from_file_location("tasi_travel_map_builder", module_path)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_build_map_attachment_payload_includes_render_and_download_urls() -> None:
    module = _load_module()

    payload = module.build_map_attachment_payload(
        user_id="u1",
        html_relative_path="travel/maps/trip_map.html",
        title="Trip Map",
        api_base_url="http://127.0.0.1:10706",
        route_data={
            "routes": [
                {
                    "mode": "walking",
                    "start": {"name": "钟楼", "lat": 34.2610, "lng": 108.9423},
                    "end": {"name": "鼓楼", "lat": 34.2594, "lng": 108.9402},
                    "precomputed_route": {"distance": 350},
                }
            ]
        },
        tencent_referer="TESTKEY",
    )

    assert "attachments" in payload
    assert len(payload["attachments"]) == 1
    attachment = payload["attachments"][0]
    assert attachment["type"] == "html_view"
    assert attachment["title"] == "Trip Map"
    assert attachment["path"] == "travel/maps/trip_map.html"
    assert attachment["render_url"] == (
        "http://127.0.0.1:10706/file/render?user_id=u1&path=travel/maps/trip_map.html"
    )
    assert attachment["download_url"] == (
        "http://127.0.0.1:10706/file/download?user_id=u1&path=travel/maps/trip_map.html"
    )
    assert payload["tencent_route_url"].startswith("https://apis.map.qq.com/uri/v1/routeplan?")
    assert "type=walk" in payload["tencent_route_url"]
    assert "referer=TESTKEY" in payload["tencent_route_url"]
    assert attachment["tencent_route_url"] == payload["tencent_route_url"]


def test_load_routes_accepts_legacy_day_route_points_schema() -> None:
    module = _load_module()
    workspace_root = Path("test/.tasi_travel_map_tmp") / uuid.uuid4().hex
    workspace_root.mkdir(parents=True, exist_ok=True)
    artifact = workspace_root / "legacy_trip.json"
    artifact.write_text(
        """
        {
          "days": [
            {
              "title": "Day 1",
              "transport_modes": ["步行"],
              "route_points": [
                {"name": "A", "coordinates": [34.2610, 108.9423], "type": "hotel"},
                {"name": "B", "coordinates": [34.2594, 108.9402], "type": "attraction"},
                {"name": "C", "coordinates": [34.2589, 108.9397], "type": "dining"}
              ]
            }
          ]
        }
        """,
        encoding="utf-8",
    )

    try:
        route_data = module._load_routes(artifact)

        assert route_data["legacy_source"] is True
        assert len(route_data["routes"]) == 2
        assert route_data["routes"][0]["id"] == "D1-R1"
        assert route_data["routes"][0]["group"] == "Day 1"
        assert route_data["routes"][0]["start"]["name"] == "A"
        assert route_data["routes"][0]["end"]["name"] == "B"
    finally:
        shutil.rmtree(workspace_root, ignore_errors=True)


def test_load_routes_accepts_waypoint_itinerary_schema() -> None:
    module = _load_module()
    workspace_root = Path("test/.tasi_travel_map_tmp") / uuid.uuid4().hex
    workspace_root.mkdir(parents=True, exist_ok=True)
    artifact = workspace_root / "waypoint_trip.json"
    artifact.write_text(
        """
        {
          "meta": {
            "title": "北京 - 成都五日游"
          },
              "waypoints": [
                {"id": "beijing", "name": "北京", "lat": 39.9042, "lng": 116.4074, "day": 0},
                {"id": "chengdu_station", "name": "成都东站", "lat": 30.6897, "lng": 104.0897, "day": 1},
                {"id": "taikooli", "name": "太古里", "lat": 30.6586, "lng": 104.0872, "day": 1},
                {"id": "wenshu", "name": "文殊院", "lat": 30.6736, "lng": 104.0777, "day": 2},
                {"id": "pandabase", "name": "熊猫基地", "lat": 30.7236, "lng": 104.1433, "day": 2}
              ]
            }
        """,
        encoding="utf-8",
    )

    try:
        route_data = module._load_routes(artifact)

        assert route_data["waypoint_source"] is True
        assert len(route_data["routes"]) == 2
        assert route_data["routes"][0]["group"] == "Day 1"
        assert route_data["routes"][0]["start"]["name"] == "成都东站"
        assert route_data["routes"][0]["end"]["name"] == "太古里"
    finally:
        shutil.rmtree(workspace_root, ignore_errors=True)


def test_resolve_tencent_key_reads_env_example_file() -> None:
    module = _load_module()
    workspace_root = Path("test/.tasi_travel_map_tmp") / uuid.uuid4().hex
    workspace_root.mkdir(parents=True, exist_ok=True)
    env_file = workspace_root / ".env.example"
    env_file.write_text("TENCENT_KEY=TEST-KEY-FROM-EXAMPLE\n", encoding="utf-8")

    try:
        assert module._resolve_tencent_key(base_dir=workspace_root) == "TEST-KEY-FROM-EXAMPLE"
    finally:
        shutil.rmtree(workspace_root, ignore_errors=True)
