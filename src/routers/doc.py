
from src.api.security import AuthorizedRoute
from fastapi import APIRouter
from src.api.sys_api.doc_api import upload_doc, doc_list, doc_info, delete_doc, add_session_context

router = APIRouter(route_class=AuthorizedRoute)

router.post("/upload_doc", tags=["upload doc and process"], summary="upload doc and split chunks save into knowledge base")(upload_doc)
router.post("/session_context_add", tags=["upload doc and process"], summary="parse uploaded docs into current session context")(add_session_context)
router.get("/doc_info", tags=["get doc info"], summary="get doc info")(doc_info)
router.get("/doc_list", tags=["list docs"], summary="list docs of knowledge base")(doc_list)
router.delete("/delete_doc", tags=["delete doc"], summary="delete doc by doc id")(delete_doc)
