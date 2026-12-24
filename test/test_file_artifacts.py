import shutil
import uuid
from pathlib import Path

from common.file_artifacts import (
    candidate_workspace_relative_paths,
    extract_download_urls,
    extract_render_urls,
    extract_tencent_route_urls,
    linkify_file_urls,
    normalize_workspace_relative_path,
    parse_file_url,
    resolve_existing_workspace_relative_path,
    resolve_workspace_relative_path,
)


def test_normalize_workspace_relative_path_strips_workspace_prefix() -> None:
    assert normalize_workspace_relative_path("workspace/reports/result.html") == "reports/result.html"
    assert normalize_workspace_relative_path("./workspace/reports/result.html") == "reports/result.html"
    assert normalize_workspace_relative_path("reports/result.html") == "reports/result.html"


def test_candidate_workspace_relative_paths_preserves_original_and_alias() -> None:
    assert candidate_workspace_relative_paths("workspace/reports/result.html") == [
        "workspace/reports/result.html",
        "reports/result.html",
    ]


def test_extract_render_and_download_urls_from_workspace_text() -> None:
    text = "已生成文件：workspace/reports/result.html"
    api_root = "http://127.0.0.1:10706"

    render_urls = extract_render_urls(text, user_id="u1", api_root_url=api_root)
    download_urls = extract_download_urls(text, api_root_url=api_root, extra={"user_id": "u1"})

    assert render_urls == [
        "http://127.0.0.1:10706/file/render?user_id=u1&path=workspace/reports/result.html"
    ]
    assert download_urls == [
        "http://127.0.0.1:10706/file/download?user_id=u1&path=workspace/reports/result.html"
    ]


def test_extract_urls_from_windows_workspace_file_path() -> None:
    text = r"输出文件：D:\workspace\tasi_agents\workspace\admin\output\walmart_report_20260914\walmart_sales_report.html"
    api_root = "http://127.0.0.1:10706"

    assert extract_render_urls(text, user_id="admin", api_root_url=api_root) == [
        "http://127.0.0.1:10706/file/render?user_id=admin&path=output/walmart_report_20260914/walmart_sales_report.html"
    ]


def test_extract_urls_from_windows_workspace_directory_and_file_table() -> None:
    text = (
        "输出目录：`D:\\workspace\\tasi_agents\\workspace\\admin\\output\\walmart_report_20260914\\`\n"
        "| 文件 | 说明 |\n"
        "| `walmart_sales_report.html` | 深度分析报告 |\n"
        "| `correlation_heatmap.png` | 相关性热力图 |\n"
    )
    api_root = "http://127.0.0.1:10706"

    assert extract_render_urls(text, user_id="admin", api_root_url=api_root) == [
        "http://127.0.0.1:10706/file/render?user_id=admin&path=output/walmart_report_20260914/walmart_sales_report.html",
        "http://127.0.0.1:10706/file/render?user_id=admin&path=output/walmart_report_20260914/correlation_heatmap.png",
    ]
    assert extract_download_urls(text, api_root_url=api_root, extra={"user_id": "admin"}) == [
        "http://127.0.0.1:10706/file/download?user_id=admin&path=output/walmart_report_20260914/walmart_sales_report.html",
        "http://127.0.0.1:10706/file/download?user_id=admin&path=output/walmart_report_20260914/correlation_heatmap.png",
    ]


def test_linkify_file_urls_converts_workspace_path_and_file_api_links() -> None:
    text = "查看 workspace/reports/result.html 或 /file/download?user_id=u1&path=workspace/reports/result.html"
    linked = linkify_file_urls(text, user_id="u1", api_root_url="http://127.0.0.1:10706")

    assert "[workspace/reports/result.html](http://127.0.0.1:10706/file/render?user_id=u1&path=workspace/reports/result.html)" in linked
    assert "[Download](http://127.0.0.1:10706/file/download?user_id=u1&path=workspace/reports/result.html)" in linked


def test_extract_tencent_route_urls_reads_text_and_attachments() -> None:
    text = "腾讯地图：https://apis.map.qq.com/uri/v1/routeplan?type=walk&referer=TESTKEY"
    urls = extract_tencent_route_urls(
        text,
        extra={
            "attachments": [
                {
                    "tencent_route_url": "https://apis.map.qq.com/uri/v1/routeplan?type=drive&referer=TESTKEY2"
                }
            ]
        },
    )

    assert urls == [
        "https://apis.map.qq.com/uri/v1/routeplan?type=walk&referer=TESTKEY",
        "https://apis.map.qq.com/uri/v1/routeplan?type=drive&referer=TESTKEY2",
    ]


def test_example_workspace_path_is_not_linkified_or_extracted() -> None:
    text = "HTML 文件路径示例：travel/maps/xian_20260501_trip.html"

    linked = linkify_file_urls(text, user_id="111111", api_root_url="http://127.0.0.1:10706")
    render_urls = extract_render_urls(text, user_id="111111", api_root_url="http://127.0.0.1:10706")
    download_urls = extract_download_urls(text, api_root_url="http://127.0.0.1:10706", extra={"user_id": "111111"})

    assert linked == text
    assert render_urls == []
    assert download_urls == []


def test_resolve_workspace_relative_path_uses_close_match_in_same_dir() -> None:
    workspace_root = Path("test/.file_artifacts_tmp") / uuid.uuid4().hex
    target = workspace_root / "travel" / "maps" / "xian_trip_2026.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("ok", encoding="utf-8")

    try:
        assert resolve_workspace_relative_path("travel/maps/xian_wuyi_trip.html", workspace_root) == "travel/maps/xian_trip_2026.html"
    finally:
        shutil.rmtree(workspace_root, ignore_errors=True)


def test_resolve_existing_workspace_relative_path_strips_trailing_backtick() -> None:
    workspace_root = Path("test/.file_artifacts_tmp") / uuid.uuid4().hex
    target = workspace_root / "travel" / "maps" / "beijing_chengdu_trip.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("ok", encoding="utf-8")

    try:
        assert (
            resolve_existing_workspace_relative_path("travel/maps/beijing_chengdu_trip.html`", workspace_root)
            == "travel/maps/beijing_chengdu_trip.html"
        )
    finally:
        shutil.rmtree(workspace_root, ignore_errors=True)


def test_parse_file_url_extracts_render_query() -> None:
    parsed = parse_file_url("/file/render?user_id=111111&path=travel/maps/xian_trip_2026.html")

    assert parsed == {
        "kind": "render",
        "user_id": "111111",
        "path": "travel/maps/xian_trip_2026.html",
        "doc_id": "",
    }
