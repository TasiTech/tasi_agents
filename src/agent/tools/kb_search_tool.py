
import json
import asyncio
from typing import List, Optional, Any, Dict

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.knowledge_base.knowledge_base_client import KnowledgeBaseClient
from src.common import g_config
from src.common.citations import citation_title, citations_from_kb_references


class KBSearchTool(BaseTool):
    """Knowledge base search tool implemented as a `Tool`.

    Parameters accepted:
    - `query` (str): 用户查询文本，必需
    - `top_k` (int): 返回的条目数，默认 3
    - `user_id` (str): 用户 ID，默认 "default_user"
    - `kb_id` (str): 知识库 ID，默认 "default_kb"
    - `doc_ids` (List[str]): 可选的文档 id 列表
    """

    def __init__(self, platform_managed=False):
        self._platform_managed = platform_managed

    @property
    def name(self) -> str:
        return "kb_search"

    @property
    def description(self) -> str:
        return "Search the internal knowledge base and return top passages as JSON." 

    @property
    def parameters(self) -> Dict[str, Any]:
        schema = {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "用户查询文本"},
                "top_k": {"type": "integer", "description": "返回结果数", "default": 3},
                "user_id": {"type": "string", "description": "用户 ID", "default": "default_user"},
                "kb_id": {"type": "string", "description": "知识库 ID", "default": "default_kb"},
                "kb_ids": {"type": "array", "items": {"type": "string"}, "description": "Knowledge bases to search; overrides kb_id when nonempty. Top K applies to each KB."},
                "doc_ids": {"type": "array", "items": {"type": "string"}, "description": "可选的文档 id 列表"},
                "retrieval_type": {"type": "string", "description": "检索类型", "default": "rt_vector", "enum": ["rt_vector", "rt_keyword", "rt_hybrid"]},
                "retrieval_threshold": {"type": "number", "description": "检索阈值", "default": 0.1},
                "doc_version": {"type": "string", "description": "Document version filter"},
            },
            "required": ["query"],
        }
        if self._platform_managed:
            schema["properties"] = {name: schema["properties"][name] for name in ("query", "top_k", "kb_id")}
            schema["properties"]["kb_id"] = {"type": "string", "description": "An assigned knowledge base ID. Omit to use the Agent's configured selection."}
            schema["properties"]["top_k"].update(minimum=1, maximum=10)
        return schema

    async def execute(self, query: str, top_k: int = 3,
                       user_id: str = "default_user", 
                       kb_id: str | None = None,
                       doc_ids: Optional[List[str]] = None, 
                       retrieval_type="rt_vector", 
                       retrieval_threshold=0.1,
                       doc_version: str = "",
                       kb_ids: Optional[List[str]] = None) -> ToolResult:  # type: ignore
        try:
            doc_ids = doc_ids or []
            metadata = {"doc_version": doc_version.strip()} if doc_version and doc_version.strip() else None

            kb_server = g_config.get("knowledge_base", {}).get("server_url", "http://localhost:10706")
            kb_client = KnowledgeBaseClient(kb_server)

            # `retrieve` 是同步函数，在线程池中调用以避免阻塞事件循环
            selected_kb_ids = list(dict.fromkeys(str(value).strip() for value in (kb_ids or []) if str(value).strip()))
            if not selected_kb_ids:
                selected_kb_ids = [kb_id or (None if self._platform_managed else "default_kb")]
            responses = await asyncio.gather(*(
                asyncio.to_thread(kb_client.retrieve, user_id, selected_kb, query, doc_ids, top_k, retrieval_type, retrieval_threshold, metadata)
                for selected_kb in selected_kb_ids
            ))
            reference_list = []
            for selected_kb, resp in zip(selected_kb_ids, responses):
                for reference in resp.get("reference_list", []) if isinstance(resp, dict) else []:
                    if not isinstance(reference, dict):
                        continue
                    item = dict(reference)
                    item["metadata"] = dict(item.get("metadata") or {})
                    if selected_kb:
                        item["metadata"]["kb_id"] = selected_kb
                    reference_list.append(item)
            citations = citations_from_kb_references(reference_list)

            items: List[Dict[str, Any]] = []
            for citation in citations:
                metadata = citation.get("metadata") if isinstance(citation.get("metadata"), dict) else {}
                items.append(
                    {
                        "citation_id": citation.get("id", ""),
                        "title": citation_title(citation, ""),
                        "chaptername": metadata.get("chaptername") or metadata.get("chapter_name") or "",
                        "sectionname": metadata.get("sectionname") or metadata.get("section_name") or "",
                        "content": citation.get("content", ""),
                    }
                )

            return ToolResult(success=True, content=json.dumps({"items": items, "citations": citations}, ensure_ascii=False))

        except Exception as e:
            return ToolResult(success=False, error=str(e))
