from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api.sys_api.file_api import (
    download_file_api, export_message_pdf_api, list_workspace_files_api,
    onlyoffice_config_api, onlyoffice_source_api, render_file_api,
)

router = APIRouter(route_class=AuthorizedRoute)

router.get("/download", tags=["download file"], summary="download a workspace or document file")(download_file_api)
router.get("/render", tags=["render file"], summary="render a workspace or document file inline")(render_file_api)
router.get("/list", tags=["list workspace files"], summary="list renderable workspace files")(list_workspace_files_api)
router.post("/export_message_pdf", tags=["export file"], summary="export an assistant message as a PDF file")(export_message_pdf_api)
router.post("/onlyoffice/config", include_in_schema=False)(onlyoffice_config_api)
router.get("/onlyoffice/source", include_in_schema=False)(onlyoffice_source_api)


@router.get("/sandbox_artifacts")
def sandbox_artifacts(user_id: str, session_id: str):
    from src.agent.sandbox import sandbox_service
    return {"artifacts": sandbox_service.artifacts(user_id, session_id)}
