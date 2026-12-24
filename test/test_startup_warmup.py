from __future__ import annotations

from types import SimpleNamespace

from src import startup_warmup


def test_warmup_jieba_initializes_and_segments(monkeypatch):
    calls = []

    fake_jieba = SimpleNamespace(
        initialize=lambda: calls.append("initialize"),
        cut_for_search=lambda query: calls.append(query) or ["启动", "预热"],
    )
    monkeypatch.setattr("src.knowledge_base.knowledge_databases.file_db.jieba", fake_jieba)

    assert startup_warmup.warmup_jieba() is True
    assert calls == ["initialize", "启动预热 memory 记忆 搜索"]

