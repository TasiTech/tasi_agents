from __future__ import annotations

import asyncio
import io
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable

from fastapi import HTTPException
from starlette.datastructures import UploadFile

from src.cli.logging_utils import configure_cli_logging

configure_cli_logging()

SRC_ROOT = Path(__file__).resolve().parents[1]
if str(SRC_ROOT) not in sys.path:
    sys.path.append(str(SRC_ROOT))

from src.api.sys_api.agent_api import (
    CreateAgentsRequest,
    DeleteAgentsRequest,
    DeleteSkillsRequest,
    UploadSkillsRequest,
    UpdateMcpConfigsRequest,
    create_agents_api,
    delete_agents_api,
    delete_skills_api,
    get_agents_api,
    get_mcps_api,
    get_skills_api,
    upload_skills_api,
    update_agents_api,
    update_mcp_configs_api,
)
from src.api.sys_api.doc_api import (
    DocRequest,
    UploadDocRequest,
    delete_doc,
    doc_list,
    upload_doc,
)
from src.api.sys_api.llm_api import (
    UpdateLlmsRequest,
    get_llms_api,
    update_llm_configs_api,
)
from src.apps.interactive_app import InteractiveApp
from src.common.messages import AppRequestMessage, AppResponseMessage


class DesktopLocalBackend:
    @staticmethod
    def _kb_api():
        from src.api.sys_api import kb_api

        return kb_api

    @staticmethod
    def _serialize_result(result: Any) -> Dict[str, Any]:
        if hasattr(result, "model_dump"):
            return result.model_dump()
        if isinstance(result, dict):
            return result
        return {"result_code": 0, "result_message": "Success", "data": result}

    @staticmethod
    def _error_result(exc: Exception) -> Dict[str, Any]:
        if isinstance(exc, HTTPException):
            if isinstance(exc.detail, dict):
                return exc.detail
            return {"result_code": exc.status_code, "result_message": str(exc.detail)}
        return {"result_code": -1, "result_message": str(exc)}

    def _run_api(self, coroutine: Any) -> Dict[str, Any]:
        try:
            return self._serialize_result(asyncio.run(coroutine))
        except Exception as exc:
            return self._error_result(exc)

    def get_agents(self, user_id: str) -> Dict[str, Any]:
        return self._run_api(get_agents_api(user_id))

    def create_agent(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_api(create_agents_api(CreateAgentsRequest(user_id=user_id, agent_name=agent_name, agent_config=agent_config)))

    def update_agent(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_api(update_agents_api(CreateAgentsRequest(user_id=user_id, agent_name=agent_name, agent_config=agent_config)))

    def delete_agent(self, user_id: str, agent_name: str) -> Dict[str, Any]:
        return self._run_api(delete_agents_api(DeleteAgentsRequest(user_id=user_id, agent_name=agent_name)))

    def get_mcps(self, user_id: str) -> Dict[str, Any]:
        return self._run_api(get_mcps_api(user_id))

    def update_mcp_configs(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_api(update_mcp_configs_api(UpdateMcpConfigsRequest(user_id=user_id, mcp_configs=mcp_configs)))

    def get_llms(self, user_id: str | None = None) -> Dict[str, Any]:
        return self._run_api(get_llms_api(user_id))

    def update_llm_configs(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]:
        return self._run_api(update_llm_configs_api(UpdateLlmsRequest(user_id=user_id, llms=llms)))

    def get_skills(self, user_id: str) -> Dict[str, Any]:
        return self._run_api(get_skills_api(user_id))

    def delete_skill(self, user_id: str, skill_dir: str) -> Dict[str, Any]:
        return self._run_api(delete_skills_api(DeleteSkillsRequest(user_id=user_id, skill_dir=skill_dir)))

    def list_docs(self, user_id: str) -> Dict[str, Any]:
        return self._run_api(doc_list(user_id))

    def delete_doc(self, user_id: str, doc_id: str) -> Dict[str, Any]:
        return self._run_api(delete_doc(DocRequest(user_id=user_id, doc_id=doc_id)))

    def upload_docs(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]:
        buffers: list[io.BytesIO] = []
        upload_files: list[UploadFile] = []
        try:
            for file_path in file_paths:
                path = Path(file_path)
                data = path.read_bytes()
                buffer = io.BytesIO(data)
                buffers.append(buffer)
                upload_files.append(UploadFile(file=buffer, size=len(data), filename=path.name))
            req_data = UploadDocRequest(user_id=user_id).model_dump_json()
            return self._run_api(upload_doc(data=req_data, files=upload_files))
        finally:
            for upload_file in upload_files:
                try:
                    upload_file.file.close()
                except Exception:
                    pass
            for buffer in buffers:
                try:
                    buffer.close()
                except Exception:
                    pass

    def upload_skills(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]:
        buffers: list[io.BytesIO] = []
        upload_files: list[UploadFile] = []
        try:
            for file_path in file_paths:
                path = Path(file_path)
                data = path.read_bytes()
                buffer = io.BytesIO(data)
                buffers.append(buffer)
                upload_files.append(UploadFile(file=buffer, size=len(data), filename=path.name))
            req_data = UploadSkillsRequest(user_id=user_id).model_dump_json()
            return self._run_api(upload_skills_api(data=req_data, files=upload_files))
        finally:
            for upload_file in upload_files:
                try:
                    upload_file.file.close()
                except Exception:
                    pass
            for buffer in buffers:
                try:
                    buffer.close()
                except Exception:
                    pass

    def list_kbs(self, user_id: str) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(kb_api.knowledge_list(kb_api.KnowledgeBaseListRequest(user_id=user_id)))

    def create_kb(self, user_id: str, kb_id: str) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(kb_api.knowledge_create(kb_api.KnowledgeBaseCreateRequest(user_id=user_id, kb_id=kb_id)))

    def delete_kb(self, user_id: str, kb_id: str) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(kb_api.knowledge_delete_kb(kb_api.KnowledgeBaseDeleteRequest(user_id=user_id, kb_id=kb_id)))

    def kb_docs(self, user_id: str, kb_id: str) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(kb_api.knowledge_kb_docs(kb_api.KnowledgeBaseKBDocRequest(user_id=user_id, kb_id=kb_id)))

    def add_docs_to_kb(
        self,
        user_id: str,
        kb_id: str,
        doc_ids: list[str],
        start_ends: dict[str, list[int]] | None = None,
    ) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(
            kb_api.knowledge_add(
                kb_api.KnowledgeBaseAddRequest(
                    user_id=user_id,
                    kb_id=kb_id,
                    doc_ids=doc_ids,
                    start_ends=start_ends,
                )
            )
        )

    def kb_tasks_info(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(
            kb_api.knowledge_tasks_info(kb_api.KnowledgeBaseGetTasksInfoRequest(user_id=user_id, task_ids=task_ids))
        )

    def delete_doc_from_kb(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(
            kb_api.knowledge_delete_doc(
                kb_api.KnowledgeBaseDeleteDocRequest(user_id=user_id, kb_id=kb_id, doc_id=doc_id)
            )
        )

    def search_kb(
        self,
        *,
        user_id: str,
        kb_id: str,
        query: str,
        top_k: int = 5,
        retrieval_type: str = "rt_hybrid",
    ) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(
            kb_api.knowledge_retrieval(
                kb_api.KnowledgeBaseRetrievalRequest(
                    user_id=user_id,
                    kb_id=kb_id,
                    query=query,
                    top_k=top_k,
                    retrieval_type=retrieval_type,
                )
            )
        )

    def search_kb_image(
        self,
        *,
        user_id: str,
        kb_id: str,
        picture_data: str,
        top_k: int = 5,
        retrieval_type: str = "rt_hybrid",
    ) -> Dict[str, Any]:
        kb_api = self._kb_api()
        return self._run_api(
            kb_api.knowledge_retrieval_picture(
                kb_api.KnowledgeBasePictureRetrievalRequest(
                    user_id=user_id,
                    kb_id=kb_id,
                    picture_data=picture_data,
                    top_k=top_k,
                    retrieval_type=retrieval_type,
                )
            )
        )

    def stream_interactive_chat(self, req: AppRequestMessage):
        app = InteractiveApp(req=req)
        try:
            for raw_chunk in app.run():
                chunk = raw_chunk.strip()
                if not chunk:
                    continue
                yield AppResponseMessage(**json.loads(chunk))
        finally:
            app.close()


__all__ = ["DesktopLocalBackend"]
