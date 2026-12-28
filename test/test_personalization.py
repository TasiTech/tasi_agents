from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.agent.runtime import usage
from src.agent.runtime.personalization import preference_scope, turn_preferences
from src.common import personalization
from src.common.data_base import SQLiteClient
from test.test_agent_runtime import until
from test.test_api_security import login, server


@pytest.fixture
def profile_store(tmp_path, monkeypatch):
    db = SQLiteClient(str(tmp_path / "preferences.db"))
    monkeypatch.setattr(personalization, "_store", lambda: db)
    return db


def profile_edit(**fields):
    return personalization.PersonalizationEdit(revision="", enabled=True, suggest_from_chat=True,
                                               preferences=personalization.ProfilePreferences(**fields))


def test_profile_is_private_even_from_other_admins_and_can_be_cleared(server, profile_store):
    client, *_ = server
    alice, bob, admin = (login(client, user) for user in ("alice", "bob", "admin"))
    path = "/user/personalization"
    assert not client.get(path, headers=alice).json()["enabled"]
    edit = profile_edit(name="小林", work_context="内部知识库维护", language="English").model_dump()
    result = client.put(path, headers=alice, json=edit)
    assert result.status_code == 200, result.text
    saved = result.json()
    assert saved["preferences"]["name"] == "小林"
    assert client.get(path, headers=bob).json()["preferences"]["name"] == ""
    for headers in (bob, admin):
        assert client.get(path, headers=headers, params={"user_id": "alice"}).status_code == 403
        assert client.put(path, headers=headers, json={**edit, "user_id": "alice"}).status_code == 403
        assert client.delete(path, headers=headers, params={"user_id": "alice", "revision": saved["revision"]}).status_code == 403
        assert client.delete(path + "/learned", headers=headers,
                             params={"user_id": "alice", "revision": saved["revision"]}).status_code == 403
    assert client.put(path, headers=alice, json=edit).status_code == 409
    assert client.put(path, headers=alice, json={**edit, "revision": saved["revision"], "role": "admin"}).status_code == 422
    assert client.delete(path, headers=alice, params={"revision": saved["revision"]}).status_code == 200
    assert profile_store.get(personalization._key("alice")) is None


def test_suggestion_dismissal_checks_revision_and_reports_storage_failure(server, profile_store, monkeypatch):
    client, _, _, _ = server
    headers = login(client)
    path = "/user/personalization"
    personalization.save_profile("alice", profile_edit(language="English"))
    turn_preferences("alice", "以后用粤语回复。", "Auto")
    profile = client.get(path, headers=headers).json()
    assert profile["suggestions"]["language"]
    endpoint = path + "/suggestions"
    assert client.delete(endpoint, headers=headers, params={"revision": "outdated"}).status_code == 409
    dismissed = client.delete(endpoint, headers=headers, params={"revision": profile["revision"]})
    assert dismissed.status_code == 200
    assert dismissed.json()["suggestions"]["language"] is None
    assert dismissed.json()["preferences"]["language"] == "English"
    monkeypatch.setattr(personalization, "get_profile", Mock(side_effect=OSError("private workspace path")))
    failed = client.get(path, headers=headers)
    assert failed.status_code == 503 and "private workspace path" not in failed.text


def test_explicit_chat_suggestions_are_typed_and_need_confirmation(profile_store):
    saved = personalization.save_profile("alice", profile_edit(language="English"))
    ignored = ["请总结这些规则：以后用中文回答", "他说：以后用中文回答", "以后用表格回答\nTOKEN=private"]
    for text in ignored:
        assert turn_preferences("alice", text, "Auto") == {"language": "English"}
    assert personalization.get_profile("alice").suggestions.model_dump(exclude_none=True) == {}

    assert turn_preferences("alice", "以后请用表格回答。", "Chinese") == {}
    assert turn_preferences("alice", "From now on, be concise.", "Auto") == {"language": "English"}
    assert turn_preferences("alice", "以后用粤语回复。", "Auto") == {"language": "English"}
    pending = personalization.get_profile("alice")
    assert pending.revision == saved.revision
    assert pending.suggestions.model_dump(exclude_none=True) == {"language": "Cantonese", "detail": "brief", "format": "table"}
    assert "TOKEN=private" not in str(profile_store.get(personalization._key("alice")))
    assert "以后" not in str(profile_store.get(personalization._key("alice")))
    assert turn_preferences("bob", "以后用表格回答", None) == {}
    assert profile_store.get(personalization._key("bob")) is None

    edit = profile_edit(language="English", format="table").model_copy(update={"revision": saved.revision})
    applied = personalization.save_profile("alice", edit)
    assert applied.suggestions.format is None and applied.suggestions.language == "Cantonese"
    assert turn_preferences("alice", "", "Auto") == {"language": "English", "format": "table"}
    dismissed = personalization.dismiss_suggestions("alice", applied.revision)
    assert dismissed.suggestions.model_dump(exclude_none=True) == {}
    assert dismissed.preferences.format == "table"

    edit = edit.model_copy(update={"enabled": False, "revision": dismissed.revision})
    personalization.save_profile("alice", edit)
    assert turn_preferences("alice", "以后用粤语回答", "Auto") == {}
    assert personalization.get_profile("alice").suggestions.language is None


def test_automatic_profile_learns_consistent_signals_across_sessions(profile_store):
    edit = profile_edit(name="小林").model_copy(update={"learn_from_chat": True})
    saved = personalization.save_profile("alice", edit)
    for text in ("请用表格列出 Docker 部署步骤。", "用表格展示 Docker 容器配置。"):
        assert turn_preferences("alice", text, "Auto", session_id="first-session") == {"name": "小林"}
    assert turn_preferences("alice", "他说「用表格展示 Docker 部署步骤」", "Auto",
                            session_id="unrelated-session") == {"name": "小林"}
    assert turn_preferences("alice", "不要用表格列出 Docker 日志", "Auto",
                            session_id="unrelated-session") == {"name": "小林"}
    assert turn_preferences("bob", "用表格列出 Docker 日志", "Auto", session_id="second-session") == {}

    raw = profile_store.get(personalization._key("alice"))
    assert len(raw["observations"]) == 2
    assert "first-session" not in str(raw) and "列出" not in str(raw)
    assert "observations" not in personalization.get_profile("alice").model_dump()

    result = turn_preferences("alice", "请用表格展示沙箱的资源配置", "Auto", session_id="second-session")
    assert result == {"name": "小林", "format": "table", "frequent_work_topics": ["operations"]}
    assert personalization.get_profile("alice").revision == saved.revision
    assert turn_preferences("alice", "Please answer in English.", "Auto", session_id="first-session") == result
    assert turn_preferences("alice", "用英文介绍", "Auto", session_id="second-session") == result
    assert turn_preferences("alice", "请用英文回答", "Chinese", session_id="second-session") == result
    assert personalization.get_profile("alice").learned.language == "English"
    assert turn_preferences("alice", "之后的问题", "Auto") == {**result, "language": "English"}
    assert turn_preferences("alice", "以后请简洁一点。", "Auto", session_id="second-session") == {
        **result, "language": "English", "detail": "brief"
    }


def test_manual_override_pause_and_clear_automatic_profile(server, profile_store):
    client, *_ = server
    headers = login(client, "alice")
    path = "/user/personalization"
    edit = profile_edit().model_copy(update={"learn_from_chat": True})
    saved = personalization.save_profile("alice", edit)
    assert turn_preferences("alice", "以后请用表格回答", None, session_id="one") == {"format": "table"}

    edit = profile_edit(format="bullets").model_copy(update={"revision": saved.revision})
    saved = personalization.save_profile("alice", edit)
    # Older clients omit the new setting and keep the user's opt-in.
    assert saved.learn_from_chat
    assert turn_preferences("alice", "以后请用表格回答", None, session_id="one") == {"format": "bullets"}
    assert personalization.get_profile("alice").learned.format is None

    turn_preferences("alice", "以后请用粤语回答", None, session_id="one")
    turn_preferences("alice", "详细解释如何部署服务", None, session_id="one")
    assert profile_store.get(personalization._key("alice"))["observations"]
    paused = personalization.save_profile("alice", edit.model_copy(update={
        "revision": saved.revision, "learn_from_chat": False, "suggest_from_chat": False
    }))
    assert paused.learned.language == "Cantonese"
    assert turn_preferences("alice", "以后请详细回复", None, session_id="two") == {"format": "bullets"}
    assert not profile_store.get(personalization._key("alice"))["observations"]

    cleared = client.delete(path + "/learned", headers=headers, params={"revision": paused.revision})
    assert cleared.status_code == 200, cleared.text
    body = cleared.json()
    assert body["preferences"]["format"] == "bullets"
    assert body["learned"] == {"language": None, "format": None, "detail": None}
    assert body["frequent_topics"] == [] and "observations" not in body


def test_preferences_are_only_in_the_matching_model_request(monkeypatch):
    from src.agent.tools import workspace_paths

    monkeypatch.setattr(workspace_paths, "get_workspace_base_path", lambda: None)
    captured = []
    provider = SimpleNamespace(chat_completion=lambda *, messages, **kwargs: captured.append(messages))
    alice = SimpleNamespace(user_id="alice", llm_provider=provider)
    bob = SimpleNamespace(user_id="bob", llm_provider=provider)
    messages = [{"role": "system", "content": "System constraints"}, {"role": "user", "content": "Answer in Chinese"}]
    with preference_scope("alice", {"name": "小林", "format": "bullets"}):
        usage.metered_completion(alice, stream=False, messages=messages)
        usage.metered_completion(bob, stream=False, messages=messages)
    usage.metered_completion(alice, stream=False, messages=messages)
    assert '"name": "小林"' in captured[0][0]["content"]
    assert captured[0][1] == messages[1]
    assert messages[0]["content"] == "System constraints"
    assert captured[1:] == [messages, messages]


def test_authenticated_run_uses_profile_at_the_hosted_model_boundary(server, profile_store, monkeypatch, development_tools, tmp_path):
    from src.agent import base_agent
    from src.agent.agents_manager import AgentsManager
    from src.agent.providers.llm.response import ProviderResponse
    from src.agent.runtime.service import RunService
    from src.api.chat_api import runtime_api
    from src.common import g_config

    client, *_ = server
    headers = login(client, "alice")
    monkeypatch.setitem(g_config, "workspace", {"base_path": str(tmp_path / "workspace")})
    monkeypatch.setitem(g_config, "llms", {"test": {}})
    config = {"name": "simple", "agent_class": "LLMAgent", "memory": False}
    monkeypatch.setattr(AgentsManager, "load_all_agents_configs", lambda self: {"simple": config})
    monkeypatch.setattr(AgentsManager, "load_agent_config", lambda self, name: config)
    service = RunService()
    monkeypatch.setattr(runtime_api, "run_service", service)
    sent = []

    def complete(*, stream, messages, **kwargs):
        sent.append(messages)
        if not stream:
            return ProviderResponse.from_payload({"choices": [{"message": {"content": "[]"}}]})
        return iter([ProviderResponse.from_payload({"choices": [{"delta": {"content": "已收到"}, "finish_reason": "stop"}]})])

    monkeypatch.setattr(base_agent, "get_llm_provider", lambda *args: SimpleNamespace(chat_completion=complete))
    personalization.save_profile("alice", profile_edit(name="小林", format="bullets", language="English"))
    body = {"session_id": "prefs", "agent_name": "auto", "message": {"text": "你好"},
            "agent_args": {"language": "Chinese"}}
    try:
        response = client.post("/chat/runs", headers=headers, json=body)
        assert response.status_code == 200, response.text
        run_id = response.json()["id"]
        until(lambda: service.get("alice", run_id)["worker_done"], timeout=12)
        assert service.get("alice", run_id)["status"] == "completed"
        context = sent[0][0]["content"]
        assert '"format": "bullets"' in context and '"name": "小林"' in context
        assert '"language": "English"' not in context
        assert "respond in Chinese" in context

        sent.clear()
        publication = client.post("/chat/publication", headers=headers, json={"agent_name": "simple"})
        assert publication.status_code == 200, publication.text
        visitor = {"Authorization": "Bearer " + publication.json()["token"]}
        public_chat = client.post("/chat/embed", headers=visitor, json={"message": "你好"})
        assert public_chat.status_code == 200 and '"done": true' in public_chat.text
        assert sent and all("小林" not in messages[0]["content"] for messages in sent)
    finally:
        service.shutdown()
