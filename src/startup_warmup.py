from __future__ import annotations

import time

from src.common import logger


def warmup_jieba() -> bool:
    started_at = time.perf_counter()
    try:
        from src.knowledge_base.knowledge_databases import file_db

        jieba = file_db.jieba
        if jieba is None:
            logger.warning("Startup warmup skipped jieba because the library is not available.")
            return False

        initialize = getattr(jieba, "initialize", None)
        if callable(initialize):
            initialize()
        list(jieba.cut_for_search("启动预热 memory 记忆 搜索"))
        logger.info("Startup warmup initialized jieba in %.2fs.", time.perf_counter() - started_at)
        return True
    except Exception as e:
        logger.warning("Startup warmup failed to initialize jieba: %s", e)
        return False


def warmup_startup_dependencies() -> None:
    started_at = time.perf_counter()
    jieba_ready = warmup_jieba()
    logger.info(
        "Startup warmup completed in %.2fs (jieba_ready=%s).",
        time.perf_counter() - started_at,
        jieba_ready,
    )
