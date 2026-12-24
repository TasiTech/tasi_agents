import asyncio

from src.api.sys_api import kb_api


class _FakeDatabase:
    def __init__(self):
        self.values = {}

    def hget(self, key, field, default=None):
        return self.values.get((key, field), default)

    def hset(self, key, field, value):
        self.values[(key, field)] = value
        return True


def test_set_process_persists_zero_progress_message(monkeypatch) -> None:
    fake_database = _FakeDatabase()
    monkeypatch.setattr(kb_api, "database_client", fake_database)

    kb_api._set_process("admin", "doc_1", "task_1", prog=0.0, msg="queued")

    assert fake_database.values[("task_admin", "task_1")] == {
        "doc_id": "doc_1",
        "task_id": "task_1",
        "progress": 0,
        "progress_msg": "queued",
    }


def test_knowledge_add_returns_initial_progress_message(monkeypatch, development_tools) -> None:
    fake_database = _FakeDatabase()
    fake_database.values[("documents_admin", "doc_1")] = {
        "doc_name": "paper.pdf",
        "doc_store_mode": "local",
        "doc_location": "D:/tmp/paper.pdf",
    }
    monkeypatch.setattr(kb_api, "database_client", fake_database)
    monkeypatch.setattr(kb_api, "random_uuid", lambda: "task_1")

    class FakeThread:
        def __init__(self, *args, **kwargs):
            pass

        def start(self):
            pass

    monkeypatch.setattr(kb_api.threading, "Thread", FakeThread)

    response = asyncio.run(
        kb_api.knowledge_add(
            kb_api.KnowledgeBaseAddRequest(
                user_id="admin",
                kb_id="kb_1",
                doc_ids=["doc_1"],
            )
        )
    )

    assert response.doc_tasks == [
        {
            "doc_id": "doc_1",
            "task_id": "task_1",
            "status": "processing",
            "message": "doc_id doc_1 queued for processing",
            "progress": 0,
            "progress_msg": "doc_id doc_1 queued for processing",
        }
    ]
    assert fake_database.values[("task_admin", "task_1")]["progress_msg"] == "doc_id doc_1 queued for processing"
