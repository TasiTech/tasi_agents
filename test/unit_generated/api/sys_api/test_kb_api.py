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

MODULE_PATH = "src.api.sys_api.kb_api"
SOURCE_FILE = "src/api/sys_api/kb_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['_build_knowledge_db', '_get_knowledge_db', 'KnowledgeBaseCreateRequest', 'KnowledgeBaseListRequest', 'KnowledgeBaseListResponse', 'KnowledgeBaseAddRequest', 'KnowledgeBaseAddResponse', 'KnowledgeBaseGetTasksInfoRequest', 'KnowledgeBaseGetTasksInfoResponse', 'KnowledgeBaseDeleteDocRequest', 'KnowledgeBaseKBDocRequest', 'KnowledgeBaseKBDocResponse', 'KnowledgeBaseDeleteRequest', 'KnowledgeBaseRetrievalRequest', 'KnowledgeBasePictureRetrievalRequest', 'KnowledgeBaseSnapshot', 'KnowledgeBaseRetrievalResponse', 'knowledge_create', 'knowledge_list', '_set_process', 'doc_process_worker', 'knowledge_add', 'knowledge_tasks_info', 'knowledge_delete_doc', 'knowledge_kb_docs', 'knowledge_delete_kb', 'knowledge_retrieval', 'knowledge_retrieval_picture', 'knowledge_snapshot']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1}, {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1}, {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1}, {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1}, {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1}, {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1}, {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1}, {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1}, {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1}, {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1}, {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1}, {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_build_knowledge_db() -> None:
    assert_function_snapshot(SOURCE_FILE, '_build_knowledge_db', {'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0001_build_knowledge_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_build_knowledge_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_build_knowledge_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_build_knowledge_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_build_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_get_knowledge_db() -> None:
    assert_function_snapshot(SOURCE_FILE, '_get_knowledge_db', {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0002_get_knowledge_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_get_knowledge_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_get_knowledge_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_get_knowledge_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_knowledge_db', 'is_async': False, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_knowledge_create() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_create', {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1})


def test_behavior_positive_1__0003_knowledge_create() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_knowledge_create() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_knowledge_create() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_knowledge_create() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_create', 'is_async': True, 'signature': '(req: KnowledgeBaseCreateRequest)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_knowledge_list() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_list', {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0004_knowledge_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_knowledge_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_knowledge_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_knowledge_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_list', 'is_async': True, 'signature': '(req: KnowledgeBaseListRequest = Depends())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_set_process() -> None:
    assert_function_snapshot(SOURCE_FILE, '_set_process', {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1})


def test_behavior_positive_1__0005_set_process() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_set_process() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_set_process() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_set_process() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_set_process', 'is_async': False, 'signature': "(user_id, doc_id, task_id, prog: float = None, msg = '')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_doc_process_worker() -> None:
    assert_function_snapshot(SOURCE_FILE, 'doc_process_worker', {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1})


def test_behavior_positive_1__0006_doc_process_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_doc_process_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_doc_process_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_doc_process_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'doc_process_worker', 'is_async': False, 'signature': '(req, doc_id, doc_name, doc_store_mode, doc_location, task_id, start_page, end_page, callback)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_knowledge_add() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_add', {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1})


def test_behavior_positive_1__0007_knowledge_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_knowledge_add() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_knowledge_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_knowledge_add() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_add', 'is_async': True, 'signature': '(req: KnowledgeBaseAddRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_knowledge_tasks_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_tasks_info', {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1})


def test_behavior_positive_1__0008_knowledge_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_knowledge_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_knowledge_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_knowledge_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_tasks_info', 'is_async': True, 'signature': '(req: KnowledgeBaseGetTasksInfoRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_knowledge_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_delete_doc', {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0009_knowledge_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_knowledge_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_knowledge_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_knowledge_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_doc', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteDocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_knowledge_kb_docs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_kb_docs', {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0010_knowledge_kb_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_knowledge_kb_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_knowledge_kb_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_knowledge_kb_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_kb_docs', 'is_async': True, 'signature': '(req: KnowledgeBaseKBDocRequest = Depends())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_knowledge_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_delete_kb', {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1})


def test_behavior_positive_1__0011_knowledge_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_knowledge_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_knowledge_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_knowledge_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_delete_kb', 'is_async': True, 'signature': '(req: KnowledgeBaseDeleteRequest = Depends())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_knowledge_retrieval() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_retrieval', {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1})


def test_behavior_positive_1__0012_knowledge_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_knowledge_retrieval() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_knowledge_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_knowledge_retrieval() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval', 'is_async': True, 'signature': '(req: KnowledgeBaseRetrievalRequest = Body(...))', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_knowledge_retrieval_picture() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_retrieval_picture', {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1})


def test_behavior_positive_1__0013_knowledge_retrieval_picture() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_knowledge_retrieval_picture() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_knowledge_retrieval_picture() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_knowledge_retrieval_picture() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_retrieval_picture', 'is_async': True, 'signature': '(req: KnowledgeBasePictureRetrievalRequest = Body())', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_knowledge_snapshot() -> None:
    assert_function_snapshot(SOURCE_FILE, 'knowledge_snapshot', {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1})


def test_behavior_positive_1__0014_knowledge_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_knowledge_snapshot() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_knowledge_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_knowledge_snapshot() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'knowledge_snapshot', 'is_async': True, 'signature': '(req: KnowledgeBaseSnapshot = Body())', 'occurrence': 1}, variant=2)
