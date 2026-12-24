import importlib

from src.common import g_config, logger


class KnowledgeDBFactory(object):
    KnowledgeDBDict = {
        "elastic_search": ("src.knowledge_base.knowledge_databases.elastic_search_db", "ElasticSearchDB"),
        "chroma": ("src.knowledge_base.knowledge_databases.chroma_db", "ChromaDB"),
        "faiss": ("src.knowledge_base.knowledge_databases.faiss_db", "FaissDB"),
        "file": ("src.knowledge_base.knowledge_databases.file_db", "FileDB"),
    }

    @classmethod
    def create_knowledge_db(cls, knowledge_db_type, **kwargs):
        embedding_config = g_config.get("embedding", {}) or {}
        if not embedding_config and knowledge_db_type != "file":
            logger.warning(
                "No embedding config found. Force knowledge db type from %s to file.",
                knowledge_db_type,
            )
            knowledge_db_type = "file"

        if knowledge_db_type not in cls.KnowledgeDBDict:
            raise KeyError(f"Unsupported knowledge db type: {knowledge_db_type}")

        module_name, class_name = cls.KnowledgeDBDict[knowledge_db_type]
        module = importlib.import_module(module_name)
        db_cls = getattr(module, class_name)
        return db_cls(**kwargs)
