from pathlib import Path

from src.agent.memory.memory import Memory
from src.common import g_config


def _build_file_memory(tmp_path: Path) -> Memory:
    return Memory.from_config(
        {
            "vector_store": {
                "provider": "file",
                "config": {
                    "path": str(tmp_path / "memory_store"),
                },
            }
        }
    )


def test_local_memory_file_backend_stores_atomic_user_memory_with_dedup(tmp_path, monkeypatch):
    original_memory_config = dict(g_config.get("memory", {}) or {})
    g_config["memory"] = {"backend": "file", "top_k": 5}

    try:
        memory = _build_file_memory(tmp_path)
        backend = memory._ensure_backend("tester")

        monkeypatch.setattr(backend._db, "_detect_search_backend", lambda: (None, None))
        monkeypatch.setattr(backend._db, "_rerank_reference", lambda query, chunks: chunks)
        monkeypatch.setattr(
            backend._db,
            "_generate_search_keywords",
            lambda query, metadata=None: [query, "apple", "orchard", "banana"],
        )

        first_add = memory.add(
            [
                {"role": "user", "content": "记住我喜欢 apple orchards."},
                {"role": "assistant", "content": "验证: apple orchard preference 已记录。"},
            ],
            user_id="tester",
            session_id="session_alpha",
        )
        second_add = memory.add(
            [
                {"role": "user", "content": "记住我喜欢 apple orchards."},
                {"role": "assistant", "content": "验证: banana storage tips use dry and ventilated place."},
            ],
            user_id="tester",
            session_id="session_alpha",
        )

        assert first_add["results"][0]["id"] == "mem_user_tester"
        assert second_add["results"][0]["id"] == "mem_user_tester"
        assert backend._db.get_all_doc_ids("memory") == ["mem_user_tester"]

        stored_files = list((tmp_path / "memory_store").rglob("*.md"))
        assert len(stored_files) == 1
        stored_text = stored_files[0].read_text(encoding="utf-8")
        assert stored_text.count("记住我喜欢 apple orchards.") == 1

        snapshot = backend._db.index_snapshot("memory", ["mem_user_tester"], None)
        assert len(snapshot["data"]) == 3
        for item in snapshot["data"]:
            metadata = item["_source"]["metadata"]
            assert metadata["doc_id"] == "mem_user_tester"
            assert metadata["session_id"] == "session_alpha"
            assert metadata["memory_key"]
            assert metadata["category"] in {"preference", "project_note"}
            assert "memory" not in metadata
            assert "memory_query" not in metadata
            assert "memory_answer" not in metadata
            assert "memory_roles" not in metadata

        search_result = memory.search("banana", user_id="tester")
        assert search_result["results"]
        assert any("banana storage tips" in item["memory"] for item in search_result["results"])
    finally:
        g_config["memory"] = original_memory_config


def test_local_memory_file_backend_search_is_global_across_sessions(tmp_path, monkeypatch):
    original_memory_config = dict(g_config.get("memory", {}) or {})
    g_config["memory"] = {"backend": "file", "top_k": 10}

    try:
        memory = _build_file_memory(tmp_path)
        backend = memory._ensure_backend("tester")

        monkeypatch.setattr(backend._db, "_detect_search_backend", lambda: (None, None))
        monkeypatch.setattr(backend._db, "_rerank_reference", lambda query, chunks: chunks)
        monkeypatch.setattr(backend._db, "_generate_search_keywords", lambda query, metadata=None: [query, "shared"])

        memory.add(
            [
                {"role": "user", "content": "记住 shared old session document content"},
                {"role": "assistant", "content": "old session answer"},
            ],
            user_id="tester",
            session_id="old_session",
        )
        memory.add(
            [
                {"role": "user", "content": "记住 shared current session question"},
                {"role": "assistant", "content": "current session answer"},
            ],
            user_id="tester",
            session_id="current_session",
        )

        current_result = memory.search("shared", user_id="tester")
        memories = [item["memory"] for item in current_result["results"]]
        assert any("current session" in item for item in memories)
        assert any("old session" in item for item in memories)
    finally:
        g_config["memory"] = original_memory_config


def test_local_memory_file_backend_skips_system_and_limits_result_size(tmp_path, monkeypatch):
    original_memory_config = dict(g_config.get("memory", {}) or {})
    g_config["memory"] = {"backend": "file", "top_k": 5}

    try:
        memory = _build_file_memory(tmp_path)
        backend = memory._ensure_backend("tester")

        monkeypatch.setattr(backend._db, "_detect_search_backend", lambda: (None, None))
        monkeypatch.setattr(backend._db, "_rerank_reference", lambda query, chunks: chunks)
        monkeypatch.setattr(backend._db, "_generate_search_keywords", lambda query, metadata=None: [query, "needle"])

        memory.add(
            [
                {"role": "system", "content": "## Session document snapshot\nneedle forbidden document dump"},
                {"role": "user", "content": "记住 needle " + ("user detail " * 400)},
                {"role": "assistant", "content": "assistant detail " * 400},
            ],
            user_id="tester",
            session_id="long_session",
        )

        stored_text = "\n".join(path.read_text(encoding="utf-8") for path in (tmp_path / "memory_store").rglob("*.md"))
        assert "SYSTEM:" not in stored_text
        assert "forbidden document dump" not in stored_text

        search_result = memory.search("needle", user_id="tester")
        assert search_result["results"]
        first_memory = search_result["results"][0]["memory"]
        assert len(first_memory) <= 900 + len("\n...[truncated]")
        assert "forbidden document dump" not in first_memory
        assert "...[truncated]" in first_memory
    finally:
        g_config["memory"] = original_memory_config


def test_local_memory_file_backend_ignores_ephemeral_chat_without_memory_signal(tmp_path, monkeypatch):
    original_memory_config = dict(g_config.get("memory", {}) or {})
    g_config["memory"] = {"backend": "file", "top_k": 5}

    try:
        memory = _build_file_memory(tmp_path)
        backend = memory._ensure_backend("tester")

        monkeypatch.setattr(backend._db, "_detect_search_backend", lambda: (None, None))
        monkeypatch.setattr(backend._db, "_rerank_reference", lambda query, chunks: chunks)

        result = memory.add(
            [
                {"role": "user", "content": "今天天气怎么样？"},
                {"role": "assistant", "content": "我无法直接查看实时天气。"},
            ],
            user_id="tester",
            session_id="casual_session",
        )

        assert result["results"] == []
        assert backend._db.get_all_doc_ids("memory") == []
    finally:
        g_config["memory"] = original_memory_config
