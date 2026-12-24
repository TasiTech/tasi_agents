from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.knowledge_base.knowledge_base_client"
SOURCE_FILE = "src/knowledge_base/knowledge_base_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['KnowledgeBaseClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1}, {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_knowledgebaseclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.__init__', {'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1})


def test_behavior_positive_1__0001_knowledgebaseclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_knowledgebaseclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_knowledgebaseclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_knowledgebaseclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.__init__', 'is_async': False, 'signature': '(self, server_url)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_knowledgebaseclient_add_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.add_doc', {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0002_knowledgebaseclient_add_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_knowledgebaseclient_add_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_knowledgebaseclient_add_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_knowledgebaseclient_add_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.add_doc', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_knowledgebaseclient_retrieve() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.retrieve', {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1})


def test_behavior_positive_1__0003_knowledgebaseclient_retrieve() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_knowledgebaseclient_retrieve() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_knowledgebaseclient_retrieve() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_knowledgebaseclient_retrieve() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_knowledgebaseclient_retrieve_image() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.retrieve_image', {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1})


def test_behavior_positive_1__0004_knowledgebaseclient_retrieve_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_knowledgebaseclient_retrieve_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_knowledgebaseclient_retrieve_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_knowledgebaseclient_retrieve_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.retrieve_image', 'is_async': False, 'signature': '(self, user_id, kb_id, query, doc_ids, top_k = 3, retrieval_type = RETRIEVAL_TYPE_VECTOR, retrieval_threshold = 0.7)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_knowledgebaseclient_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.delete_kb', {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1})


def test_behavior_positive_1__0005_knowledgebaseclient_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_knowledgebaseclient_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_knowledgebaseclient_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_knowledgebaseclient_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_kb', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_knowledgebaseclient_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.delete_doc', {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1})


def test_behavior_positive_1__0006_knowledgebaseclient_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_knowledgebaseclient_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_knowledgebaseclient_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_knowledgebaseclient_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.delete_doc', 'is_async': False, 'signature': '(self, user_id, kb_id, doc_id)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_knowledgebaseclient_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KnowledgeBaseClient.snapshot', {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1})


def test_behavior_positive_1__0007_knowledgebaseclient_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_knowledgebaseclient_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_knowledgebaseclient_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_knowledgebaseclient_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KnowledgeBaseClient.snapshot', 'is_async': False, 'signature': '(self, user_id, kb_id)', 'occurrence': 1}, variant=2)
