import asyncio
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

from src.agent.runtime.models import UsageQuota
from src.agent.runtime.programmatic import ProgrammaticTool
from src.agent.runtime.store import RunCapacity, RunStore
from src.agent.runtime.usage import consume, metered_completion, record, record_agent_invocation, save_quota, usage_summary
from test.test_agent_runtime import factory, request, runtime
from test.test_api_security import login, server
from test.test_programmatic_tools import Remote, actor, sandbox


def test_quota_checks_and_increments_are_atomic_across_store_connections(runtime):
    save_quota(runtime.store(), "alice", UsageQuota(daily_mcp_calls=3))

    def dispatch(_):
        try:
            consume("alice", "mcp_calls", "analyst")
            return True
        except RunCapacity:
            return False

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(dispatch, range(12))) == 3
    assert usage_summary(RunStore(runtime.path()), "alice")["today"]["mcp_calls"] == 3
    assert usage_summary(runtime.store(), "bob")["today"]["mcp_calls"] == 0


def test_model_usage_counts_cumulative_stream_once_and_missing_reports(runtime):
    from src.agent.llm_agent import LLMAgent

    calls = []

    def complete(*, stream, **kwargs):
        calls.append(stream)
        if stream:
            return iter([
                SimpleNamespace(usage={"prompt_tokens": 6}),
                SimpleNamespace(usage={"prompt_tokens": 6, "completion_tokens": 4, "total_tokens": 10}),
            ])
        return {"choices": []}

    agent = object.__new__(LLMAgent)
    agent.user_id = "alice"
    agent.name = "analyst"
    agent.model_name = "mock"
    agent.args = {}
    agent.llm_provider = SimpleNamespace(chat_completion=complete)
    save_quota(runtime.store(), "alice", UsageQuota(daily_tokens=10))
    assert agent._call_llm([], stream=False) == {"choices": []}
    assert len(list(agent._call_llm([]))) == 2
    with pytest.raises(RunCapacity, match="daily reported tokens"):
        agent._call_llm([], stream=False)
    summary = usage_summary(runtime.store(), "alice")
    assert calls == [False, True]
    assert summary["today"]["unreported_model_calls"] == 1
    model = summary["breakdown"][0]
    assert (model["agent"], model["model"], model["input_tokens"], model["output_tokens"], model["tokens"]) == (
        "analyst", "mock", 6, 4, 10,
    )


def test_model_token_and_call_quotas_roll_over_by_period(runtime, monkeypatch):
    from src.agent.runtime import usage

    days = iter(("2026-12-30", "2026-12-31", "2027-01-01"))
    monkeypatch.setattr(usage, "utc_day", lambda: next(days))
    save_quota(runtime.store(), "alice", UsageQuota(daily_model_calls=1, monthly_tokens=10))
    agent = SimpleNamespace(user_id="alice", name="analyst", model_name="mock", args={}, llm_provider=SimpleNamespace(
        chat_completion=lambda **kwargs: {"usage": {"total_tokens": 10}},
    ))
    metered_completion(agent, stream=False)
    with pytest.raises(RunCapacity, match="monthly reported tokens"):
        metered_completion(agent, stream=False)
    metered_completion(agent, stream=False)


def test_programmatic_mcp_and_sandbox_dispatch_respect_user_quotas(runtime, sandbox):
    save_quota(runtime.store(), "alice", UsageQuota(daily_mcp_calls=1, daily_sandbox_jobs=1))
    remote = Remote()
    program = ProgrammaticTool(actor(), [remote])
    code = "from tasi_tools import call_tool\ncall_tool('query', {'value': 1})\ncall_tool('query', {'value': 2})"
    result = asyncio.run(program.execute(code, ["query"]))
    assert not result.success and "quota reached" in result.error
    assert remote.calls == [{"value": 1}]
    second = asyncio.run(program.execute(code, ["query"]))
    assert not second.success and "sandbox executions" in second.error
    summary = usage_summary(runtime.store(), "alice")["today"]
    assert summary["mcp_calls"] == 1 and summary["sandbox_jobs"] == 1 and summary["sandbox_ms"] > 0


def test_usage_api_private_reads_admin_limits_and_idempotent_run_charging(server, runtime, factory):
    client, _, _, _ = server
    alice, bob, admin = (login(client, name) for name in ("alice", "bob", "admin"))
    quota = {"user_id": "alice", "quota": {"daily_runs": 1}}
    assert client.put("/chat/usage/quota", headers=alice, json=quota).status_code == 403
    assert client.get("/chat/usage?user_id=alice", headers=bob).status_code == 403
    assert client.put("/chat/usage/quota", headers=admin, json={**quota, "user_id": "missing"}).status_code == 404
    assert client.put("/chat/usage/quota", headers=admin, json=quota).status_code == 200
    body = {"session_id": "chat", "agent_name": "analyst", "client_request_id": "first", "message": {"text": "hello"}}
    first = client.post("/chat/runs", headers=alice, json=body)
    assert first.status_code == 200, first.text
    assert client.post("/chat/runs", headers=alice, json=body).json()["id"] == first.json()["id"]
    second = client.post("/chat/runs", headers=alice, json={**body, "session_id": "other", "client_request_id": "second"})
    assert second.status_code == 429 and "quota reached" in second.text
    assert client.get("/chat/usage?user_id=alice", headers=admin).json()["today"]["runs"] == 1
    assert client.get("/chat/usage", headers=bob).json()["today"]["runs"] == 0
    assert client.put("/chat/usage/quota", headers=admin, json={**quota, "quota": {}}).json()["quota"]["daily_runs"] is None


def test_activity_summary_counts_turns_agent_dispatch_and_retrievals_once(server, runtime, monkeypatch):
    from src.agent.agents_manager import AgentsManager
    from src.agent.runtime import store, usage
    from src.api.sys_api import kb_api
    from src.apps.interactive_app import InteractiveApp
    from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient

    client, db, _, _ = server
    monkeypatch.setattr(usage, "utc_day", lambda: "2026-12-14")
    monkeypatch.setattr(store, "utc_day", usage.utc_day)
    monkeypatch.setenv("TASI_INTERNAL_API_PORT", "10706")
    alice, bob = (login(client, name) for name in ("alice", "bob"))
    db.sadd("kbs_alice", "reports")
    monkeypatch.setattr(kb_api, "_get_knowledge_db", lambda _: SimpleNamespace(search=lambda **_: ([], 0)))

    record("alice", "2026-12-02", "analyst", "", {"runs": 2})
    run_store = runtime.store()
    assert run_store.create(request(), "background", run_store.settings())[1] is True
    assert run_store.create(request(), "background", run_store.settings())[1] is False

    agent = SimpleNamespace(user_id="alice", name="analyst")
    monkeypatch.setattr(AgentsManager, "create_agent", lambda *args, **kwargs: agent)
    app = InteractiveApp(request(), resolved_config={"agent_class": "LLMAgent", "name": "analyst"})
    monkeypatch.setattr(app, "_agent_generate", lambda query, images: iter(()))
    app._background_usage_recorded = True
    app.generate("Background question")
    app._background_usage_recorded = False
    app.generate("Foreground question")
    assert not getattr(app, "run_error", None)
    record_agent_invocation(SimpleNamespace(user_id="alice", name="researcher"))

    query = {"user_id": "alice", "kb_id": "reports", "query": "policy"}
    assert client.post("/kb/knowledge_retrieval", headers=alice, json=query).status_code == 200
    assert client.post("/kb/knowledge_retrieval", headers=bob, json=query).status_code == 403
    assert KnowledgeBaseClient("http://127.0.0.1:10706/kb").retrieve("alice", "reports", "policy", [])["reference_list"] == []

    activity = client.get("/chat/usage", headers=alice).json()["activity"]
    assert activity == {
        "today": {"user_uses": 2, "agent_uses": 3, "kb_calls": 2},
        "this_month": {"user_uses": 4, "agent_uses": 5, "kb_calls": 2},
    }
    assert client.get("/chat/usage", headers=bob).json()["activity"]["today"] == {
        "user_uses": 0, "agent_uses": 0, "kb_calls": 0,
    }
    ranks = client.get("/chat/usage/rankings", headers=alice).json()
    assert ranks["knowledge_bases"] == [{"name": "reports", "count": 2}]


def test_usage_rankings_are_sorted_bounded_and_private(server, runtime, monkeypatch):
    from src.agent.runtime import usage

    client, _, _, _ = server
    monkeypatch.setattr(usage, "utc_day", lambda: "2026-12-14")
    alice, admin = (login(client, name) for name in ("alice", "admin"))
    for count in range(1, 23):
        user = f"user-{count:02}"
        record(user, "2026-12-14", f"agent-{count:02}", "", {"runs": count})
        record(user, "2026-12-14", "", "", {"kb_calls": count}, knowledge_base=(user, f"kb-{count:02}"))
    record("alice", "2026-12-02", "", "", {"runs": 100, "kb_calls": 100})
    record("alice", "2026-12-14", "researcher", "", {"user_turns": 1, "agent_invocations": 3})
    record("alice", "2026-12-14", "", "", {"kb_calls": 2}, knowledge_base=("bob", "shared"))
    record("bob", "2026-12-14", "", "", {"kb_calls": 4}, knowledge_base=("bob", "shared"))

    for limit in (5, 10, 20):
        response = client.get("/chat/usage/rankings", headers=admin, params={"limit": limit})
        assert response.status_code == 200, response.text
        ranks = response.json()
        for category in ("users", "agents", "knowledge_bases"):
            counts = [row["count"] for row in ranks[category]]
            assert len(counts) == limit and counts == sorted(counts, reverse=True)
        assert ranks["users"][0] == {"name": "alice", "count": 101}
        assert ranks["agents"][0] == {"name": "loop_agent", "count": 100}
        assert ranks["knowledge_bases"][0]["count"] == 22
        assert len(ranks["trend"]) == 14
        assert ranks["trend"][0] == {"day": "2026-12-01", "users": 0, "agents": 0, "knowledge_bases": 0}
        assert ranks["trend"][1] == {"day": "2026-12-02", "users": 100, "agents": 100, "knowledge_bases": 100}
        assert ranks["trend"][-1] == {"day": "2026-12-14", "users": 254, "agents": 256, "knowledge_bases": 259}
    assert {"name": "shared", "owner": "bob", "count": 6} in ranks["knowledge_bases"]

    today = client.get("/chat/usage/rankings", headers=alice, params={"period": "today", "limit": 20}).json()
    assert today["users"] == [{"name": "alice", "count": 1}]
    assert today["agents"] == [{"name": "researcher", "count": 3}]
    assert today["knowledge_bases"] == [{"name": "shared", "count": 2}]
    assert today["trend"] == [{"day": "2026-12-14", "users": 1, "agents": 3, "knowledge_bases": 2}]
    assert client.get("/chat/usage/rankings", headers=admin, params={"limit": 6}).status_code == 422


def test_usage_rankings_custom_dates_filter_both_charts_inclusively(server, runtime, monkeypatch):
    from src.agent.runtime import usage

    client, _, _, _ = server
    monkeypatch.setattr(usage, "utc_day", lambda: "2026-12-15")
    alice = login(client)
    for day, count in [("2026-11-29", 20), ("2026-11-30", 2), ("2026-12-02", 3), ("2026-12-03", 30)]:
        record("alice", day, "researcher", "", {"runs": count})
        record("alice", day, "", "", {"kb_calls": count}, knowledge_base=("alice", "reports"))

    url = "/chat/usage/rankings"
    response = client.get(url, headers=alice, params={"start_date": "2026-11-30", "end_date": "2026-12-02", "period": "today"})
    assert response.status_code == 200, response.text
    ranks = response.json()
    assert (ranks["start_date"], ranks["end_date"]) == ("2026-11-30", "2026-12-02")
    assert ranks["users"] == [{"name": "alice", "count": 5}]
    assert ranks["agents"] == [{"name": "researcher", "count": 5}]
    assert ranks["knowledge_bases"] == [{"name": "reports", "count": 5}]
    assert [row["day"] for row in ranks["trend"]] == ["2026-11-30", "2026-12-01", "2026-12-02"]
    assert [row["knowledge_bases"] for row in ranks["trend"]] == [2, 0, 3]

    for bad in (
        {"start_date": "2026-12-01"},
        {"start_date": "2026-12-02", "end_date": "2026-12-01"},
        {"start_date": "2025-01-01", "end_date": "2026-12-01"},
    ):
        assert client.get(url, headers=alice, params=bad).status_code == 422
