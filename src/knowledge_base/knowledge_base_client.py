import asyncio
import json as json_module
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit, parse_qs

import requests
from fastapi import HTTPException
from src.agent.runtime.usage import record_activity
from src.common import HttpClient, logger
from src.common.config import named_setting
from src.common import (
    RETRIEVAL_TYPE_VECTOR,
    RETRIEVAL_TYPE_KEYWORD,
    RETRIEVAL_TYPE_HYBRID,
    KNOWLEDGE_BASE_INDEX_ROOT,
)

class KnowledgeRetrievalHTTPError(RuntimeError):
    def __init__(self, status_code: int):
        self.status_code = status_code
        super().__init__(f"Knowledge base retrieval failed (HTTP {status_code})")


class KnowledgeBaseClient(object):
    def __init__(self, server_url):
        self.server_url = server_url
        self.headers = {'Connection': 'close'}

    @staticmethod
    def _uses_internal_api(url):
        target = urlsplit(url)
        return (target.hostname in {"localhost", "127.0.0.1", "::1"}
                and target.port == int(named_setting("knowledge_base", "internal_api_port", "TASI_INTERNAL_API_PORT", 10706))
                and target.path.startswith("/kb/")
                and ("src.app" in sys.modules or "src.cli.local_backend" in sys.modules))

    def _execute(self, url, method="POST", json=None, headers=None, **kwargs):
        if not self._uses_internal_api(url):
            # Separate remote KB installations need an explicitly configured,
            # user-scoped credential. Never forward the WebUI session externally.
            remote_headers = {**(headers or {})}
            token = named_setting("knowledge_base", "access_token", "TASI_KB_ACCESS_TOKEN", "")
            if token:
                remote_headers["Authorization"] = "Bearer " + token
            return HttpClient.execute_wait_response(url=url, method=method, json=json, headers=remote_headers, **kwargs)

        # Calls originating inside this server/CLI do not need to loop through
        # its public HTTP boundary. Enforce the same KB ownership rules directly.
        target = urlsplit(url)
        from src.api.sys_api import kb_api
        from src.api.security import _principal, bind_user_id, current_user
        mapping = {
            "knowledge_add": (kb_api.knowledge_add, kb_api.KnowledgeBaseAddRequest),
            "knowledge_retrieval": (kb_api.knowledge_retrieval, kb_api.KnowledgeBaseRetrievalRequest),
            "knowledge_retrieval_picture": (kb_api.knowledge_retrieval_picture, kb_api.KnowledgeBasePictureRetrievalRequest),
            "knowledge_delete_kb": (kb_api.knowledge_delete_kb, kb_api.KnowledgeBaseDeleteRequest),
            "knowledge_delete_doc": (kb_api.knowledge_delete_doc, kb_api.KnowledgeBaseDeleteDocRequest),
            "knowledge_snapshot": (kb_api.knowledge_snapshot, kb_api.KnowledgeBaseSnapshot),
        }
        endpoint, model = mapping[target.path.rsplit("/", 1)[-1]]
        payload = dict(json or {key: values[-1] for key, values in parse_qs(target.query).items()})
        if current_user() is not None:
            payload["user_id"] = bind_user_id(payload.get("user_id"))

        async def invoke():
            context = _principal.set({"user_id": payload.get("user_id"), "role": "user"})
            try:
                return await endpoint(model(**payload))
            finally:
                _principal.reset(context)

        response = requests.Response()
        try:
            try:
                asyncio.get_running_loop()
            except RuntimeError:
                result = asyncio.run(invoke())
            else:
                with ThreadPoolExecutor(max_workers=1) as executor:
                    result = executor.submit(lambda: asyncio.run(invoke())).result()
            response.status_code = 200
            result = result.model_dump() if hasattr(result, "model_dump") else result
        except HTTPException as exc:
            response.status_code = exc.status_code
            result = {"detail": exc.detail}
        response._content = json_module.dumps(result).encode()
        response.encoding = "utf-8"
        return response

    def add_doc(self, user_id: str, kb_id: str, doc_id: str):
        url = f"{self.server_url}/knowledge_add"

        headers = {"Content-Type": "application/json"}

        payload = {
            "user_id": user_id,
            "kb_id": kb_id,
            "doc_ids": [doc_id],
        }

        response = self._execute(url=url, headers=headers, json=payload)

        if response.status_code != 200:
            logger.error(f"Response status code: {response.status_code}")
            logger.error(f"Response content: {response.text}")
            raise Exception(f"Failed to upload documents")
        else:
            resp_obj = response.json()
            if resp_obj.get("result_code") != 0:
                logger.error(f"Failed to upload documents result {resp_obj.get('result_code')} message {resp_obj.get('result_message')}.")
                raise Exception(f"Failed to upload documents")
            else:
                doc_tasks = resp_obj.get("doc_tasks", [])
                return doc_tasks
            
    def retrieve(self, user_id, kb_id, query, doc_ids, top_k=3, retrieval_type=RETRIEVAL_TYPE_VECTOR, retrieval_threshold=0.7, metadata=None):
        from src.agent.vm import bridge
        if bridge.channel is not None:
            return bridge.channel.request("kb", kb_id=kb_id, query=query, top_k=top_k)
        if retrieval_type == "rt_fulltext":
            retrieval_type = RETRIEVAL_TYPE_KEYWORD
        payload = {
            "user_id": user_id,
            "kb_id": kb_id,
            "query": query,
            "doc_ids": doc_ids,
            "top_k": top_k,
            "retrieval_type": retrieval_type,
            "retrieval_threshold": retrieval_threshold,
        }
        if metadata:
            payload["metadata"] = metadata
        url = self.server_url + "/knowledge_retrieval"
        response = self._execute(url=url, method="POST", json=payload, headers=self.headers, timeout=20)
        if response is None:
            raise RuntimeError("Knowledge base retrieval did not receive a response")
        if response.status_code != 200:
            logger.error("Knowledge base retrieval failed (HTTP %d)", response.status_code)
            raise KnowledgeRetrievalHTTPError(response.status_code)

        payload = response.json()
        if payload.get("result_code", 0) != 0:
            raise RuntimeError(str(payload.get("result_message") or "Knowledge base retrieval failed"))
        if not self._uses_internal_api(url):
            record_activity(user_id, knowledge_base=(user_id, kb_id), kb_calls=1)
        return payload

    def retrieve_image(self, user_id, kb_id, query, doc_ids, top_k=3, retrieval_type=RETRIEVAL_TYPE_VECTOR, retrieval_threshold=0.7, metadata=None):
        payload = {
            "user_id": user_id,
            "kb_id": kb_id,
            "picture_url": query if isinstance(query, str) and query.startswith(("http://", "https://")) else None,
            "picture_data": query if not isinstance(query, str) or not query.startswith(("http://", "https://")) else None,
            "doc_ids": doc_ids,
            "top_k": top_k,
            "retrieval_type": retrieval_type,
            "retrieval_threshold": retrieval_threshold,
        }
        if metadata:
            payload["metadata"] = metadata

        logger.info(f"user retrieval params: {payload}")
        url = self.server_url + "/knowledge_retrieval_picture"
        response = self._execute(url=url, method="POST",
                                                    json=payload, headers=self.headers, timeout=20)
        if response is None:
            raise Exception(f"Error retrieving image chunks")
        if response.status_code != 200:
            logger.error("Request failed with status code %d %s" % (response.status_code, response.text))
            raise Exception(f"Error retrieving image chunks")

        payload = response.json()
        if payload.get("result_code", 0) == 0 and not self._uses_internal_api(url):
            record_activity(user_id, knowledge_base=(user_id, kb_id), kb_calls=1)
        return payload

    def delete_kb(self, user_id, kb_id):
        # The server expects a DELETE to /knowledge_delete_kb with kb_id as query param
        from urllib.parse import urlencode
        url = f"{self.server_url}/knowledge_delete_kb?{urlencode({'kb_id': kb_id, 'user_id': user_id})}"
        logger.info("delete kb url: %s" % url)
        response = self._execute(url, method="DELETE", headers=self.headers, timeout=5)
        if response is None:
            raise Exception(f"Error retrieving chunks")
        if response.status_code != 200:
            logger.error(f"Request failed with status code {response.status_code} {response.text}")
            raise Exception(f"Error retrieving chunks")

        return response.json()

    def delete_doc(self, user_id, kb_id, doc_id):
        url = f"{self.server_url}/knowledge_delete_doc"
        headers = {"Content-Type": "application/json"}
        payload = {
            "user_id": user_id,
            "kb_id": kb_id,
            "doc_id": doc_id,
        }
        logger.info(f"delete doc payload: {payload}")
        from urllib.parse import urlencode
        response = self._execute(url + "?" + urlencode(payload), method="DELETE", headers=headers, timeout=10)
        if response is None:
            raise Exception(f"Error deleting doc")
        if response.status_code != 200:
            logger.error(f"Request failed with status code {response.status_code} {response.text}")
            raise Exception(f"Error deleting doc")

        return response.json()
    
    def snapshot(self, user_id, kb_id):
        params = {
            "user_id": user_id,
            "kb_id": kb_id,
        }
        logger.debug(f"user retrieval params: {params}")

        response = self._execute(url=self.server_url + "/knowledge_snapshot", method="POST",
                                                    json=params, headers=self.headers, timeout=300)
        if response is None:
            raise Exception(f"Error retrieving chunks")
        if response.status_code != 200:
            logger.error(f"Request failed with status code {response.status_code} {response.text}")
            raise Exception(f"Error retrieving chunks")

        return response.json()
