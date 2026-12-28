"""Usage counters and quota checks shared by the local runtime processes."""
from datetime import date, datetime, timedelta, timezone
import sqlite3

from .models import UsageQuota


SCHEMA = """
    CREATE TABLE IF NOT EXISTS usage_quotas (
        user_id TEXT PRIMARY KEY, policy TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS usage_daily (
        user_id TEXT NOT NULL, day TEXT NOT NULL, agent TEXT NOT NULL, model TEXT NOT NULL,
        metric TEXT NOT NULL, quantity INTEGER NOT NULL,
        PRIMARY KEY(user_id, day, agent, model, metric)
    );
    CREATE INDEX IF NOT EXISTS usage_day ON usage_daily(day);
    CREATE TABLE IF NOT EXISTS knowledge_usage_daily (
        user_id TEXT NOT NULL, day TEXT NOT NULL, owner TEXT NOT NULL, kb_id TEXT NOT NULL,
        quantity INTEGER NOT NULL, PRIMARY KEY(user_id, day, owner, kb_id)
    );
    CREATE INDEX IF NOT EXISTS knowledge_usage_day ON knowledge_usage_daily(day);
"""

METRICS = (
    "runs", "model_calls", "unreported_model_calls", "input_tokens", "output_tokens", "tokens",
    "sandbox_jobs", "sandbox_ms", "mcp_calls",
    "user_turns", "agent_invocations", "kb_calls",
)
COUNT_LIMITS = {
    "runs": ("daily_runs", "background runs"),
    "model_calls": ("daily_model_calls", "model calls"),
    "sandbox_jobs": ("daily_sandbox_jobs", "sandbox executions"),
    "mcp_calls": ("daily_mcp_calls", "MCP calls"),
}


def utc_day():
    return datetime.now(timezone.utc).date().isoformat()


def month_start(day):
    return day[:7] + "-01"


def quota_for(db, user):
    row = db.execute("SELECT policy FROM usage_quotas WHERE user_id=?", (user,)).fetchone()
    return UsageQuota.model_validate_json(row[0]) if row else UsageQuota()


def totals(db, user, first, last):
    result = dict.fromkeys(METRICS, 0)
    result.update(db.execute("""SELECT metric, SUM(quantity) FROM usage_daily
        WHERE user_id=? AND day BETWEEN ? AND ? GROUP BY metric""", (user, first, last)).fetchall())
    return result


def add(db, user, day, agent, model, metrics):
    db.executemany("""INSERT INTO usage_daily VALUES(?,?,?,?,?,?)
        ON CONFLICT(user_id,day,agent,model,metric) DO UPDATE SET quantity=quantity+excluded.quantity""",
        [(user, day, str(agent or "")[:160], str(model or "")[:160], metric, count)
         for metric, count in metrics.items() if count > 0])


def check_limit(db, user, metric, first, last, limit, label):
    if limit is None:
        return
    quantity = db.execute("""SELECT COALESCE(SUM(quantity), 0) FROM usage_daily
        WHERE user_id=? AND day BETWEEN ? AND ? AND metric=?""", (user, first, last, metric)).fetchone()[0]
    if quantity >= limit:
        from .store import RunCapacity

        raise RunCapacity(f"User quota reached for {label} (UTC limit: {limit}).")


def admit(db, user, day, metric, agent="", model=""):
    """Call while holding a SQLite write transaction so the check and count are atomic."""
    quota = quota_for(db, user)
    field, label = COUNT_LIMITS[metric]
    check_limit(db, user, metric, day, day, getattr(quota, field), "daily " + label)
    if metric == "model_calls":
        check_limit(db, user, "tokens", day, day, quota.daily_tokens, "daily reported tokens")
        check_limit(db, user, "tokens", month_start(day), day, quota.monthly_tokens, "monthly reported tokens")
    add(db, user, day, agent, model, {metric: 1})


def consume(user, metric, agent="", model=""):
    from .service import run_service

    store = run_service.store()
    with store.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        day = utc_day()
        admit(db, user, day, metric, agent, model)
    return day


def record(user, day, agent, model, metrics, *, knowledge_base=None):
    from .service import run_service

    with run_service.store().connect() as db:
        add(db, user, day, agent, model, metrics)
        if knowledge_base and metrics.get("kb_calls", 0) > 0:
            owner, kb_id = knowledge_base
            db.execute("""INSERT INTO knowledge_usage_daily VALUES(?,?,?,?,?)
                ON CONFLICT(user_id,day,owner,kb_id) DO UPDATE SET quantity=quantity+excluded.quantity""",
                (user, day, owner, kb_id, metrics["kb_calls"]))


def record_activity(user, *, agent="", knowledge_base=None, **counts):
    from src.agent.tools.workspace_paths import get_workspace_base_path
    from src.common import logger

    if not user:
        return
    try:
        if get_workspace_base_path() is not None:
            record(user, utc_day(), agent, "", counts, knowledge_base=knowledge_base)
    except (OSError, ValueError, sqlite3.Error):
        logger.exception("Could not store activity counts")


def record_agent_invocation(agent, *, user_turn=False):
    record_activity(getattr(agent, "user_id", ""), agent=getattr(agent, "name", ""),
                    user_turns=int(user_turn), agent_invocations=1)


def activity_counts(counters):
    return {
        "user_uses": counters["runs"] + counters["user_turns"],
        "agent_uses": counters["runs"] + counters["agent_invocations"],
        "kb_calls": counters["kb_calls"],
    }


def usage_summary(store, user):
    day = utc_day()
    first = month_start(day)
    with store.connect() as db:
        db.execute("BEGIN")
        rows = db.execute("""SELECT agent, model, metric, SUM(quantity) AS amount
            FROM usage_daily WHERE user_id=? AND day BETWEEN ? AND ?
            GROUP BY agent, model, metric ORDER BY agent, model""", (user, first, day))
        breakdown = {}
        for agent, model, metric, amount in rows:
            breakdown.setdefault((agent, model), dict.fromkeys(METRICS, 0))[metric] = amount
        today = totals(db, user, day, day)
        this_month = totals(db, user, first, day)
        return {
            "user_id": user,
            "day": day,
            "month": first[:7],
            "quota": quota_for(db, user).model_dump(),
            "today": today,
            "this_month": this_month,
            "activity": {"today": activity_counts(today), "this_month": activity_counts(this_month)},
            "breakdown": [{"agent": agent, "model": model, **metrics}
                          for (agent, model), metrics in breakdown.items()],
        }


def usage_rankings(store, user, period, limit, *, start_date=None, end_date=None):
    from src.apps.constants import DEFAULT_AGENT_NAME

    day = utc_day()
    first_date = start_date or date.fromisoformat(month_start(day) if period == "this_month" else day)
    last_date = end_date or date.fromisoformat(day)
    first, last = first_date.isoformat(), last_date.isoformat()
    params = {"user": user, "first": first, "last": last, "limit": limit, "default_agent": DEFAULT_AGENT_NAME}
    with store.connect() as db:
        db.execute("BEGIN")
        users = db.execute("""SELECT user_id AS name, SUM(quantity) AS count
            FROM usage_daily WHERE day BETWEEN :first AND :last AND (:user IS NULL OR user_id=:user)
            AND metric IN ('runs', 'user_turns') GROUP BY user_id
            ORDER BY count DESC, name LIMIT :limit""", params)
        users = [dict(row) for row in users]
        agents = db.execute("""SELECT COALESCE(NULLIF(TRIM(agent), ''), :default_agent) AS name, SUM(quantity) AS count
            FROM usage_daily WHERE day BETWEEN :first AND :last AND (:user IS NULL OR user_id=:user)
            AND metric IN ('runs', 'agent_invocations') GROUP BY name
            ORDER BY count DESC, name LIMIT :limit""", params)
        agents = [dict(row) for row in agents]
        knowledge_bases = db.execute("""SELECT owner, kb_id AS name, SUM(quantity) AS count
            FROM knowledge_usage_daily WHERE day BETWEEN :first AND :last AND (:user IS NULL OR user_id=:user)
            GROUP BY owner, kb_id ORDER BY count DESC, name, owner LIMIT :limit""", params)
        knowledge_bases = [dict(row) for row in knowledge_bases]
        daily_counts = db.execute("""SELECT day,
            SUM(CASE WHEN metric IN ('runs', 'user_turns') THEN quantity ELSE 0 END) AS users,
            SUM(CASE WHEN metric IN ('runs', 'agent_invocations') THEN quantity ELSE 0 END) AS agents,
            SUM(CASE WHEN metric='kb_calls' THEN quantity ELSE 0 END) AS knowledge_bases
            FROM usage_daily WHERE day BETWEEN :first AND :last AND (:user IS NULL OR user_id=:user)
            AND metric IN ('runs', 'user_turns', 'agent_invocations', 'kb_calls') GROUP BY day""", params)
        by_day = {row["day"]: dict(row) for row in daily_counts}
        trend = []
        for offset in range((last_date - first_date).days + 1):
            trend_day = (first_date + timedelta(days=offset)).isoformat()
            trend.append(by_day.get(trend_day, {"day": trend_day, "users": 0, "agents": 0, "knowledge_bases": 0}))
        return {"day": day, "month": day[:7], "start_date": first, "end_date": last, "users": users, "agents": agents,
                "knowledge_bases": knowledge_bases, "trend": trend}


def save_quota(store, user, quota):
    with store.connect() as db:
        if any(value is not None for value in quota.model_dump().values()):
            db.execute("INSERT OR REPLACE INTO usage_quotas VALUES(?,?)", (user, quota.model_dump_json()))
        else:
            db.execute("DELETE FROM usage_quotas WHERE user_id=?", (user,))


def prune_usage(db):
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=93)).isoformat()
    db.execute("DELETE FROM usage_daily WHERE day<?", (cutoff,))
    db.execute("DELETE FROM knowledge_usage_daily WHERE day<?", (cutoff,))


def metered_completion(agent, *, stream, **kwargs):
    from src.common.session_store import _normalize_token_usage
    from src.common import logger
    from src.agent.tools.workspace_paths import get_workspace_base_path
    from .context import check_agent_run
    from .personalization import apply_preferences

    user = getattr(agent, "user_id", "")
    check_agent_run(agent)
    if "messages" in kwargs:
        kwargs["messages"] = apply_preferences(user, kwargs["messages"])
    if not user or get_workspace_base_path() is None:
        return agent.llm_provider.chat_completion(stream=stream, **kwargs)

    day = consume(user, "model_calls", agent.name, agent.model_name)

    def report(value):
        try:
            normalized = _normalize_token_usage(value) if isinstance(value, dict) else {}
        except OverflowError:
            normalized = {}
        if any(amount > 1_000_000_000_000 for amount in normalized.values()):
            normalized = {}
        metrics = {
            "input_tokens": normalized.get("promptTokens", 0),
            "output_tokens": normalized.get("completionTokens", 0),
            "tokens": normalized.get("totalTokens", 0),
        }
        if not normalized:
            metrics["unreported_model_calls"] = 1
        try:
            record(user, day, agent.name, agent.model_name, metrics)
        except Exception:
            logger.exception("Could not store model usage")
            raise

    def response_usage(response):
        return response.get("usage") if isinstance(response, dict) else getattr(response, "usage", None)

    try:
        response = agent.llm_provider.chat_completion(stream=stream, **kwargs)
    except Exception:
        report(None)
        raise
    if not stream:
        report(response_usage(response))
        return response

    def measured_stream():
        usage = None
        try:
            for chunk in response:
                if reported := response_usage(chunk):
                    usage = reported
                yield chunk
        finally:
            try:
                close = getattr(response, "close", None)
                if close:
                    close()
            finally:
                report(usage)

    return measured_stream()
