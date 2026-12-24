from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api.sys_api.kb_api import (
    knowledge_add,
    knowledge_capture_tuning_baseline,
    knowledge_compare_tuning,
    knowledge_create,
    knowledge_delete_chunk,
    knowledge_delete_doc,
    knowledge_delete_kb,
    knowledge_kb_docs,
    knowledge_get_tuning_baseline,
    knowledge_list,
    knowledge_retrieval,
    knowledge_retrieval_picture,
    knowledge_snapshot,
    knowledge_tasks_info,
    knowledge_update_chunk,
)

router = APIRouter(route_class=AuthorizedRoute)

router.post("/knowledge_create", tags=["Knowledge Base Management"], summary="Create knowledge base")(knowledge_create)
router.get("/knowledge_list", tags=["Knowledge Base Management"], summary="List knowledge bases")(knowledge_list)
router.get("/knowledge_tuning/baseline", tags=["Knowledge Base Tuning"], summary="Read retrieval baseline")(knowledge_get_tuning_baseline)
router.post("/knowledge_tuning/baseline", tags=["Knowledge Base Tuning"], summary="Capture retrieval baseline")(knowledge_capture_tuning_baseline)
router.post("/knowledge_tuning/compare", tags=["Knowledge Base Tuning"], summary="Compare retrieval with baseline")(knowledge_compare_tuning)
router.get("/knowledge_kb_docs", tags=["Knowledge Base Management"], summary="List knowledge base documents")(knowledge_kb_docs)
router.post("/knowledge_add", tags=["Knowledge Base Management"], summary="Add documents to knowledge base")(knowledge_add)
router.post("/knowledge_tasks_info", tags=["Knowledge Base Management"], summary="Get knowledge indexing tasks")(knowledge_tasks_info)
router.delete("/knowledge_delete_doc", tags=["Knowledge Base Management"], summary="Delete document from knowledge base")(knowledge_delete_doc)
router.delete("/knowledge_delete_chunk", tags=["Knowledge Base Management"], summary="Delete knowledge chunk")(knowledge_delete_chunk)
router.put("/knowledge_update_chunk", tags=["Knowledge Base Management"], summary="Update knowledge chunk")(knowledge_update_chunk)
router.post("/knowledge_retrieval", tags=["Knowledge Base Retrieval"], summary="Search knowledge base")(knowledge_retrieval)
router.post("/knowledge_snapshot", tags=["Knowledge Base Index Snapshot"], summary="Get index snapshot")(knowledge_snapshot)
router.delete("/knowledge_delete_kb", tags=["Knowledge Base Management"], summary="Delete knowledge base")(knowledge_delete_kb)
router.post("/knowledge_retrieval_picture", tags=["Knowledge Base Retrieval"], summary="Search knowledge base by picture")(knowledge_retrieval_picture)
