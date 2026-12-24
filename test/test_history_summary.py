from urllib.parse import quote

import pytest

from src.common import history_summary as summaries


@pytest.fixture
def history_data(monkeypatch):
    records = [
        {"session_id": f"s{i:02}", "type": "user_text", "text": f"项目 {i}", "time": f"2026-09-{i:02}T12:00:00"}
        for i in range(1, 26)
    ]
    records.extend([
        {"session_id": "wechat", "type": "user_text", "text": "微信项目", "time": "2026-09-26"},
        {"session_id": "live_hidden", "type": "user_text", "text": "private task"},
        {"session_id": "metadata_hidden", "type": "user_text", "text": "private task"},
    ])
    calls = []

    def load(**kwargs):
        calls.append(kwargs)
        return records

    monkeypatch.setattr(summaries, "load_history_records", load)
    monkeypatch.setattr(summaries, "list_session_ids", lambda **kwargs: ["empty", "metadata_hidden"])
    monkeypatch.setattr(summaries, "read_session_record", lambda **kwargs: {"metadata": {"session_type": "live_task"}} if kwargs["session_id"] == "metadata_hidden" else None)
    return records, calls


def test_pages_are_sorted_disjoint_and_contain_only_metadata(history_data):
    pages = [summaries.page_history_summaries(user_id="owner", page=page) for page in (1, 2, 3)]
    assert [len(page["sessions"]) for page in pages] == [12, 12, 2]
    ids = [session["id"] for page in pages for session in page["sessions"]]
    assert len(set(ids)) == 26
    assert ids[:2] == ["wechat", "s25"]
    assert all("records" not in session for page in pages for session in page["sessions"])
    assert pages[0]["category_counts"]["work"] == 25
    assert pages[0]["category_counts"]["wechat-clawbot"] == 1
    assert history_data[1] == [{"user_id": "owner", "limit": None}] * 3


def test_filters_apply_before_pagination_and_counts_remain_global(history_data):
    result = summaries.page_history_summaries(user_id="owner", category="work", query="项目 1", page_size=3, page=2)
    assert result["total"] == 11
    assert [s["id"] for s in result["sessions"]] == ["s16", "s15", "s14"]
    assert result["category_counts"]["all"] == 26
    category = "custom:" + quote("项目")
    custom = summaries.page_history_summaries(user_id="owner", category=category)
    assert custom["total"] == 26
    assert custom["category_counts"][category] == 26


def test_page_clamps_after_deletion_and_for_empty_results(history_data):
    result = summaries.page_history_summaries(user_id="owner", page=99)
    assert result["page"] == 3
    history_data[0][:] = history_data[0][:12]
    result = summaries.page_history_summaries(user_id="owner", page=3)
    assert result["page"] == 1
    assert result["total"] == 12
    empty = summaries.page_history_summaries(user_id="owner", query="missing", page=5)
    assert empty["page"] == 1
    assert empty["total"] == 0
    assert empty["sessions"] == []


def test_session_store_overrides_legacy_and_counts_entire_conversation(history_data, monkeypatch):
    canonical = [{"type": "final_result", "text": "answer", "time": "2026-09-29"}] * 150
    canonical.insert(0, {"type": "user_text", "text": "股票", "time": "2026-09-01"})
    monkeypatch.setattr(summaries, "list_session_ids", lambda **kwargs: ["s01"])
    monkeypatch.setattr(summaries, "read_session_record", lambda **kwargs: {"metadata": {}} if kwargs["session_id"] == "s01" else None)
    monkeypatch.setattr(summaries, "history_records_from_session", lambda session: canonical)
    result = summaries.page_history_summaries(user_id="owner", category="finance")
    assert result["total"] == 1
    assert result["sessions"][0]["title"] == "股票"
    assert result["sessions"][0]["recordCount"] == 151


def test_http_pagination_parameters_and_user_scope(history_data):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from src.api.sys_api.history_summary_api import get_history_summaries_api

    app = FastAPI()
    app.get("/summaries")(get_history_summaries_api)
    with TestClient(app) as client:
        response = client.get("/summaries", params={"user_id": " owner ", "page": 2, "page_size": 12})
        assert response.status_code == 200
        assert response.json()["page"] == 2
        assert len(response.json()["sessions"]) == 12
        assert history_data[1][-1]["user_id"] == "owner"
        assert client.get("/summaries", params={"user_id": ""}).status_code == 400
        assert client.get("/summaries", params={"user_id": "owner", "page": 0}).status_code == 422
        assert client.get("/summaries", params={"user_id": "owner", "page_size": 101}).status_code == 422
