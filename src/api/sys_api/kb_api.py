import base64
import hashlib
import threading
import time
from datetime import datetime, timezone
from functools import partial
from typing import Dict, List, Optional

from fastapi import Body, Depends, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from src.api.security import bind_user_id, current_user

from src.common.utils import random_uuid
from src.common.constants import RETRIEVAL_TYPE_REGEX
from src.doc_processor import process_doc
from src.common import handle_query, logger, KBOperResultCode, g_config, database_client
from src.knowledge_base import KnowledgeDBFactory
from src.knowledge_base.kb_defs import Chunk
from src.knowledge_base.knowledge_databases.base_db import RegexSearchError
from src.knowledge_base.tuning import TuningBaseline, TuningCase, TuningOptions, TuningRun, baseline_key, summarize_case
from src.api.base_api import BaseResponse, raise_http_exception
from src.agent.runtime.usage import record_activity
from src.agent.tools.workspace_paths import get_user_workspace_subdir, normalize_user_id



retrieval_threshold = g_config.get("knowledge_base", {}).get("retrieval", {}).get("threshold", -1)
retrieval_type = g_config.get("knowledge_base", {}).get("retrieval", {}).get("type", "rt_vector")
top_k = g_config.get("knowledge_base", {}).get("retrieval", {}).get("top_k", 3)

_LOCAL_KB_DB_TYPES = {"faiss", "chroma", "file"}
_KNOWLEDGE_DB_CACHE: Dict[str, tuple[tuple, object]] = {}
_KNOWLEDGE_DB_CACHE_LOCK = threading.Lock()


def _get_knowledge_db_config() -> Dict:
    db_config = dict(g_config.get("knowledge_base", {}).get("db", {}) or {})
    knowledge_db_type = db_config.get("type", "elastic_search")
    if knowledge_db_type == "elasticsearch":
        knowledge_db_type = "elastic_search"
    db_config["type"] = knowledge_db_type
    return db_config


def _knowledge_db_config_signature(db_config: Dict) -> tuple:
    return (
        db_config.get("type"),
        db_config.get("key"),
        db_config.get("username"),
        db_config.get("password"),
        db_config.get("url"),
        db_config.get("persist_directory"),
    )


def _build_knowledge_db(user_id: str, db_config: Dict):
    knowledge_db_type = db_config.get("type", "elastic_search")
    kwargs = {
        "key": db_config.get("key"),
        "username": db_config.get("username"),
        "password": db_config.get("password"),
        "url": db_config.get("url"),
    }

    if knowledge_db_type in _LOCAL_KB_DB_TYPES:
        persist_directory = db_config.get("persist_directory")
        if persist_directory:
            kwargs["persist_directory"] = str(persist_directory)
        else:
            kbs_dir = get_user_workspace_subdir(user_id, "kbs", create=True)
            if kbs_dir is not None:
                kwargs["persist_directory"] = str(kbs_dir)

    return KnowledgeDBFactory.create_knowledge_db(knowledge_db_type, **kwargs)


def _get_knowledge_db(user_id: str):
    normalized_user_id = normalize_user_id(user_id)
    db_config = _get_knowledge_db_config()
    signature = _knowledge_db_config_signature(db_config)
    with _KNOWLEDGE_DB_CACHE_LOCK:
        cached = _KNOWLEDGE_DB_CACHE.get(normalized_user_id)
        if cached is None or cached[0] != signature:
            _KNOWLEDGE_DB_CACHE[normalized_user_id] = (signature, _build_knowledge_db(normalized_user_id, db_config))
        return _KNOWLEDGE_DB_CACHE[normalized_user_id][1]

doc_config = g_config.get("document", {})


def _normalize_positive_int(value, fallback: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return parsed if parsed > 0 else fallback


def _normalize_float(value, fallback: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return fallback


def _normalize_metadata_filter(metadata: Optional[Dict]) -> Dict:
    if not metadata:
        return {}
    normalized = {}
    doc_version = (
        metadata.get("doc_version")
        or metadata.get("document_version")
        or metadata.get("version")
    )
    if doc_version is not None and str(doc_version).strip():
        normalized["doc_version"] = str(doc_version).strip()
    return normalized


class KnowledgeBaseCreateRequest(BaseModel):
    user_id: str
    kb_id: str

class KnowledgeBaseListRequest(BaseModel):
    user_id: str

class KnowledgeBaseListResponse(BaseResponse):  
    kb_ids: List[str] = []  
    shared_kbs: List[str] = []

class KnowledgeBaseAddRequest(BaseModel):
    user_id: str
    kb_id: str
    doc_ids: Optional[List[str]]
    start_ends: Optional[Dict[str, List[int]]] = None

class KnowledgeBaseAddResponse(BaseResponse):
    doc_tasks: List[Dict]

class KnowledgeBaseGetTasksInfoRequest(BaseModel):
    user_id: str
    task_ids: list[str]

class KnowledgeBaseGetTasksInfoResponse(BaseResponse):
    task_infos: List[Dict]

class KnowledgeBaseDeleteDocRequest(BaseModel):
    user_id: str
    kb_id: str
    doc_id: str

class KnowledgeBaseDeleteChunkRequest(BaseModel):
    user_id: str
    kb_id: str
    chunk_id: str
    doc_id: Optional[str] = None

class KnowledgeBaseUpdateChunkRequest(BaseModel):
    user_id: str
    kb_id: str
    chunk_id: str
    content: str
    doc_id: Optional[str] = None

class KnowledgeBaseKBDocRequest(BaseModel):
    user_id: str
    kb_id: str

class KnowledgeBaseKBDocResponse(BaseResponse):
    doc_ids: List[str]

class KnowledgeBaseDeleteRequest(BaseModel):
    user_id: str
    kb_id: str

class KnowledgeBaseRetrievalRequest(BaseModel):
    user_id: str
    kb_id: str = None
    query: str
    top_k: Optional[int] = top_k
    doc_ids: Optional[List[str]] = None
    retrieval_type: str = retrieval_type
    retrieval_threshold: float = retrieval_threshold

    metadata: Optional[Dict] = None

class KnowledgeBasePictureRetrievalRequest(BaseModel):
    user_id: str
    kb_id: str = None
    top_k: Optional[int] = top_k
    doc_ids: Optional[List[str]] = None
    picture_url: Optional[str] = None
    picture_data: Optional[str] = None
    retrieval_type: str = retrieval_type
    retrieval_threshold: float = retrieval_threshold
    metadata: Optional[Dict] = None


class KnowledgeBaseSnapshot(BaseModel):
    user_id: str
    kb_id: str = None
    doc_ids: Optional[List[str]] = None
    fields: Optional[List[str]] = None

class KnowledgeBaseRetrievalResponse(BaseResponse):
    reference_list: List[Dict]
    reference_len: int


class KnowledgeBaseTuningBaselineRequest(BaseModel):
    user_id: str
    kb_id: str
    options: TuningOptions
    cases: list[TuningCase] = Field(min_length=1, max_length=10)


class KnowledgeBaseTuningCompareRequest(BaseModel):
    user_id: str
    kb_id: str
    baseline_id: str
    candidate_kb_id: str | None = None
    options: TuningOptions


class KnowledgeBaseTuningBaselineResponse(BaseModel):
    baseline: TuningBaseline | None


class KnowledgeBaseTuningCompareResponse(BaseModel):
    baseline_id: str
    candidate_kb_id: str
    candidate: TuningRun


def _require_kb_access(user_id: str, kb_id: str, *, creating: bool = False):
    """Validate membership and exclusive ownership on shared storage backends."""
    if current_user() is None:
        return  # trusted local CLI / in-process service call
    if not kb_id or not kb_id.strip():
        raise HTTPException(400, "kb_id is required")
    if kb_id.startswith("teamkb_"):
        raise HTTPException(403, "Team knowledge shares support read-only text retrieval")
    owned = {item.decode() if isinstance(item, bytes) else item for item in database_client.smembers(f"kbs_{user_id}")}
    if not creating and kb_id not in owned:
        raise HTTPException(403, "Knowledge base access denied")
    if _get_knowledge_db_config()["type"] in _LOCAL_KB_DB_TYPES:
        return
    # Shared Elasticsearch indexes are not isolated by the user-specific list.
    # Adopt unambiguous legacy ownership; deny existing collisions for migration.
    from src.api.sys_api.user_api import _read_user_store
    users = set(_read_user_store().get("users", {})) | {user_id, "default_user"}
    for other in users - {user_id}:
        others = {item.decode() if isinstance(item, bytes) else item for item in database_client.smembers(f"kbs_{other}")}
        if kb_id in others:
            raise HTTPException(403, "Knowledge base ownership conflict")
    key = "security:kb_owner:" + hashlib.sha256(kb_id.encode()).hexdigest()
    database_client.set(key, user_id, nx=True)
    if database_client.get(key) != user_id:
        raise HTTPException(403, "Knowledge base access denied")


async def knowledge_create(req: KnowledgeBaseCreateRequest):
    _require_kb_access(req.user_id, req.kb_id, creating=True)
    database_client.sadd(f"kbs_{req.user_id}", req.kb_id)
    return BaseResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS, result_message=f'knowledge base {req.kb_id} created successfully')

async def knowledge_list(req: KnowledgeBaseListRequest = Depends()):
    from src.common.teams import knowledge_aliases

    kb_ids = database_client.smembers(f"kbs_{req.user_id}")
    kb_ids = [kb_id.decode('utf-8') if isinstance(kb_id, bytes) else kb_id for kb_id in kb_ids]
    actor = current_user()
    shared = knowledge_aliases(req.user_id) if actor and actor["user_id"] == req.user_id else []
    return KnowledgeBaseListResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS, result_message='Knowledge bases retrieved successfully', kb_ids=kb_ids, shared_kbs=shared)


def _set_process(user_id, doc_id, task_id, prog:float=None, msg=""):
    '''  
    当文档加载过程中，随时上报加载进度
    {       
        "doc_id": doc_id,
        "task_id": task_id,
        "progress": 68,
        "progress_msg": "text mergeing finished",
    }       
    '''
    # 组合数据
    progress = 0
    if prog is not None:
        progress = int(prog*100)
    logger.info(f"Process report: doc_id {doc_id} task_id {task_id} progress {progress} msg {msg}")

    try: 
       database_client.hset(f"task_{user_id}", 
                         task_id,
                         value={
                            "doc_id": doc_id,
                            "task_id": task_id,
                            "progress": progress,
                            "progress_msg": msg,
                         }
                        )
    except Exception as e:
       logger.error(f"Process report failed: Progress Updates Error: {e}")
    #logger.debug(f"Process report saved to database: doc_id {doc_id} task_id {task_id} progress {progress} msg {msg}")
    return

def _attach_doc_version(chunks, doc_version: str):
    clean_version = str(doc_version or "").strip()
    if not clean_version:
        return chunks
    for chunk in chunks or []:
        metadata = getattr(chunk, "metadata", None)
        if isinstance(metadata, dict):
            metadata["doc_version"] = clean_version
    return chunks

def doc_process_worker(req, doc_id, doc_name, doc_store_mode, doc_location, doc_version, task_id, start_page, end_page, callback):
    from src.agent.vm.routing import block_host_tools
    block_host_tools()
    try:
        def index_callback(prog: float = None, msg: str = ""):
            if prog is not None and prog < 0:
                callback(prog=prog, msg=msg)
                return
            scaled_prog = 0.8 + ((prog or 0.0) * 0.2)
            callback(prog=min(scaled_prog, 1.0), msg=msg)

        callback(prog=0.0, msg=f"doc_id {doc_id} processing started")
        chunks = process_doc(doc_id, doc_name, doc_store_mode, doc_location, callback,start_page, end_page)
        chunks = _attach_doc_version(chunks, doc_version)
        if chunks is None or len(chunks) == 0:
            callback(prog=-1.0, msg=f"doc_id {doc_id} process failed, no chunks extracted")
            return
        else:
            logger.debug(f"doc_id {doc_id} process extracted chunks len {len(chunks)}")
            callback(prog=0.8, msg=f"doc_id {doc_id} process success, start adding to knowledge base")
        logger.debug(f"knowledge_add doc_process_worker --- adding doc_id {doc_id} to kb_id {req.kb_id} with chunks len {len(chunks)}")
        knowledge_db = _get_knowledge_db(req.user_id)
        knowledge_db.add_texts(doc_id=doc_id, kb_id=req.kb_id, chunks=chunks, callback=index_callback)
    except Exception as e:
        logger.exception(f"doc_id {doc_id} process failed for task_id {task_id}")
        callback(prog=-1.0, msg=f"doc_id {doc_id} process failed: {e}")

async def knowledge_add(req: KnowledgeBaseAddRequest = Body(...)):
    from src.agent import vm
    if vm.required():
        raise HTTPException(403, "Knowledge-base document ingestion requires an isolated VM parser")
    _require_kb_access(req.user_id, req.kb_id)
    if req.user_id is None or req.kb_id is None  or req.doc_ids is None:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             f"invalid input kb_id {req.kb_id} user_id {req.user_id} doc_id {req.doc_ids}")
    doc_tasks = []
    for doc_id in req.doc_ids:
        doc_info = database_client.hget(f"documents_{req.user_id}", doc_id)
        logger.debug(f"knowledge_add get doc_info for doc_id {doc_id} --- {doc_info}")
        if doc_info:
            doc_name = doc_info.get("doc_name")
            doc_store_mode = doc_info.get("doc_store_mode")
            doc_location = doc_info.get("doc_location")
            doc_version = str(doc_info.get("doc_version") or "").strip()
            if doc_name is None or doc_store_mode is None or doc_location is None:
                doc_task={"doc_id": doc_id, "task_id": "", "status": "failed", "message": f"doc_id {doc_id} info incomplete for user_id {req.user_id}"}
                doc_tasks.append(doc_task)
                continue

            start_end = req.start_ends.get(doc_id, [0, 100000]) if req.start_ends else [0, 100000]

            task_id = random_uuid()
            callback = partial(_set_process, req.user_id, doc_id, task_id)
            initial_msg = f"doc_id {doc_id} queued for processing"
            callback(prog=0.0, msg=initial_msg)
            threading.Thread(target=doc_process_worker, args=(req, 
                                                              doc_id,
                                                              doc_name, 
                                                              doc_store_mode, 
                                                              doc_location, 
                                                              doc_version,
                                                              task_id, 
                                                              start_end[0], start_end[1], 
                                                              callback)).start()
            doc_task = {
                "doc_id": doc_id,
                "task_id": task_id,
                "status": "processing",
                "message": initial_msg,
                "progress": 0,
                "progress_msg": initial_msg,
            }
            doc_tasks.append(doc_task)
        else:
            doc_task={"doc_id": doc_id, "task_id": "", "status": "failed", "message": f"doc_id {doc_id} not found for user_id {req.user_id}"}
            doc_tasks.append(doc_task)

    return KnowledgeBaseAddResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS, result_message=f'doc tasks processed', doc_tasks=doc_tasks)

async def knowledge_tasks_info(req: KnowledgeBaseGetTasksInfoRequest = Body(...)):
    logger.debug(f"knowledge_tasks_info req --- {req}")
    task_infos = []
    try:
        if req.task_ids and len(req.task_ids) > 0:
            for task_id in req.task_ids:
                task_info = database_client.hget(f"task_{req.user_id}", task_id)
                logger.debug(f"task_info for task_id {task_id} --- {task_info}")
                if isinstance(task_info, dict):
                    task_infos.append(task_info)
        else:
            task_infos = [info for info in database_client.hgetall(f"task_{req.user_id}").values()
                          if isinstance(info, dict)]

    except Exception as e:
        logger.error(f"knowledge_tasks_info error: {e}")
        
    return KnowledgeBaseGetTasksInfoResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                                             result_message=f'get tasks info success',
                                             task_infos=task_infos)

async def knowledge_delete_doc(req: KnowledgeBaseDeleteDocRequest = Depends()):
    _require_kb_access(req.user_id, req.kb_id)
    logger.debug(f"knowledge_delete req --- {req}")
    if (req.doc_id is None or len(req.doc_id) == 0) and (
            req.kb_id is None or len(req.kb_id) == 0):
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             f"doc_id {req.doc_id} or knowledge_base_id {req.kb_id} must be provided ")

    if req.doc_id:
        knowledge_db = _get_knowledge_db(req.user_id)
        knowledge_db.delete_doc(req.kb_id, req.doc_id)

    return BaseResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                        result_message=f'doc_id {req.doc_id} of knowledge_base_id {req.kb_id} was removed')

async def knowledge_delete_chunk(req: KnowledgeBaseDeleteChunkRequest = Body(...)):
    _require_kb_access(req.user_id, req.kb_id)
    logger.debug(f"knowledge_delete_chunk req --- {req}")
    if not req.user_id or not req.kb_id or not req.chunk_id:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "user_id, kb_id and chunk_id must be provided")

    knowledge_db = _get_knowledge_db(req.user_id)
    deleted = knowledge_db.delete_chunk(req.kb_id, req.chunk_id, doc_id=req.doc_id)
    if not deleted:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             f"chunk_id {req.chunk_id} not found in knowledge_base_id {req.kb_id}")

    return BaseResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                        result_message=f'chunk_id {req.chunk_id} of knowledge_base_id {req.kb_id} was removed')

async def knowledge_update_chunk(req: KnowledgeBaseUpdateChunkRequest = Body(...)):
    _require_kb_access(req.user_id, req.kb_id)
    logger.debug(f"knowledge_update_chunk req --- {req}")
    if not req.user_id or not req.kb_id or not req.chunk_id:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "user_id, kb_id and chunk_id must be provided")
    knowledge_db = _get_knowledge_db(req.user_id)
    updated = knowledge_db.update_chunk(req.kb_id, req.chunk_id, req.content, doc_id=req.doc_id)
    if not updated:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             f"chunk_id {req.chunk_id} not found in knowledge_base_id {req.kb_id}")

    return BaseResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                        result_message=f'chunk_id {req.chunk_id} of knowledge_base_id {req.kb_id} was updated')

async def knowledge_kb_docs(req: KnowledgeBaseKBDocRequest = Depends()):
    _require_kb_access(req.user_id, req.kb_id)
    logger.debug(f"knowledge_kb_docs req --- {req}")
    if req.kb_id is None or len(req.kb_id) == 0:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             f"knowledge_base_id {req.kb_id} must be provided ")

    knowledge_db = _get_knowledge_db(req.user_id)
    doc_ids = knowledge_db.get_all_doc_ids(req.kb_id)

    return KnowledgeBaseKBDocResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                        result_message=f'get docs of knowledge_base_id {req.kb_id} success, doc_ids {doc_ids}', doc_ids=doc_ids)

async def knowledge_delete_kb(req: KnowledgeBaseDeleteRequest = Depends()):
    _require_kb_access(req.user_id, req.kb_id)
    if req.kb_id is None or len(req.kb_id.strip()) == 0:
        return
    
    database_client.srem(f"kbs_{req.user_id}", req.kb_id)
    knowledge_db = _get_knowledge_db(req.user_id)
    knowledge_db.delete_kb(req.kb_id)
    database_client.delete(baseline_key(req.user_id, req.kb_id))
    return BaseResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS, result_message=f'knowledge kb {req.kb_id} was deleted')


async def knowledge_retrieval(req: KnowledgeBaseRetrievalRequest = Body(...)):
    return await _retrieve_knowledge(req, track_usage=True)


async def _retrieve_knowledge(req: KnowledgeBaseRetrievalRequest, *, track_usage=False):
    import os
    from src.common.teams import shared_knowledge

    owner = req.user_id
    kb_id = req.kb_id
    shared = bool(kb_id and kb_id.startswith("teamkb_"))
    if shared:
        actor = current_user()
        if not actor or actor["user_id"] != owner:
            raise HTTPException(403, "Team knowledge access is restricted to the requesting member")
        try:
            item = shared_knowledge(owner, kb_id)
        except KeyError as exc:
            raise HTTPException(403, "Team knowledge access denied") from exc
        if (_get_knowledge_db_config()["type"] in _LOCAL_KB_DB_TYPES
                and item["node"] != os.getenv("TASI_EXECUTION_NODE_ID", "")):
            raise HTTPException(409, "This shared knowledge base is stored on another execution node")
        owner, kb_id = item["owner"], item["name"]
    _require_kb_access(owner, kb_id)
    start_time = time.perf_counter()
    if len(req.query) == 0:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "query must be provided ")

    logger.info(
        "Knowledge retrieval started user_id=%s kb_id=%s retrieval_type=%s top_k=%s threshold=%s doc_ids=%s query_len=%s",
        req.user_id,
        req.kb_id,
        req.retrieval_type,
        req.top_k,
        req.retrieval_threshold,
        len(req.doc_ids or []),
        len(req.query or ""),
    )
    db_start = time.perf_counter()
    knowledge_db = _get_knowledge_db(owner)
    db_resolve_ms = (time.perf_counter() - db_start) * 1000
    normalized_top_k = _normalize_positive_int(req.top_k, top_k)
    normalized_threshold = _normalize_float(req.retrieval_threshold, retrieval_threshold)
    metadata_filter = _normalize_metadata_filter(req.metadata)
    search_start = time.perf_counter()
    mode = {"rt_fulltext": "rt_keyword", "rt_vectory": "rt_vector"}.get(req.retrieval_type, req.retrieval_type)
    search = partial(
        knowledge_db.search,
        query=req.query,
        k=normalized_top_k,
        retrieval_threshold=normalized_threshold,
        kb_id=kb_id,
        doc_ids=req.doc_ids,
        retrieval_type=mode,
        metadata=metadata_filter,
    )
    if mode == RETRIEVAL_TYPE_REGEX:
        try:
            res_list, doc_len = await run_in_threadpool(search)
        except RegexSearchError as exc:
            raise HTTPException(422, str(exc)) from exc
    else:
        res_list, doc_len = search()
    search_ms = (time.perf_counter() - search_start) * 1000
    if shared and res_list:
        fields = {"content", "text", "snippet", "score", "similarity", "title"}
        sources = {"title", "doc_name", "filename", "chaptername", "sectionname", "page"}
        shared_hits = []
        for hit in res_list:
            if not isinstance(hit, dict):
                continue
            metadata = hit.get("metadata") if isinstance(hit.get("metadata"), dict) else {}
            shared_hits.append({**{key: value for key, value in hit.items() if key in fields},
                                "metadata": {key: value for key, value in metadata.items() if key in sources}})
        res_list = shared_hits
    if res_list is None:
        res_list = []
    logger.info(
        "Knowledge retrieval completed user_id=%s kb_id=%s retrieval_type=%s top_k=%s hits=%s reference_len=%s db_resolve_ms=%.2f search_ms=%.2f total_ms=%.2f",
        req.user_id,
        req.kb_id,
        req.retrieval_type,
        normalized_top_k,
        len(res_list),
        doc_len,
        db_resolve_ms,
        search_ms,
        (time.perf_counter() - start_time) * 1000,
    )

    if track_usage:
        await run_in_threadpool(record_activity, req.user_id, knowledge_base=(owner, kb_id), kb_calls=1)
    return KnowledgeBaseRetrievalResponse(
        result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
        result_message="knowledge retrieval success",
        reference_list=res_list,
        reference_len=doc_len,
    )


def knowledge_get_tuning_baseline(user_id: str, kb_id: str) -> KnowledgeBaseTuningBaselineResponse:
    user = bind_user_id(user_id, self_only=True)
    _require_kb_access(user, kb_id)
    return KnowledgeBaseTuningBaselineResponse(baseline=database_client.get(baseline_key(user, kb_id)))


async def _run_tuning_queries(user: str, kb_id: str, options: TuningOptions, cases: list[TuningCase]) -> TuningRun:
    results = []
    for case in cases:
        started = time.perf_counter()
        response = await _retrieve_knowledge(KnowledgeBaseRetrievalRequest(
            user_id=user,
            kb_id=kb_id,
            query=case.query,
            top_k=options.top_k,
            retrieval_type=options.retrieval_type,
            retrieval_threshold=options.retrieval_threshold,
            metadata={"doc_version": options.doc_version},
        ))
        elapsed_ms = round((time.perf_counter() - started) * 1000)
        results.append(summarize_case(case, response.reference_list[:options.top_k], elapsed_ms))
    return TuningRun(
        options=options,
        results=results,
        labeled_count=sum(bool(case.expected_text) for case in cases),
        matched_count=sum(result.first_match is not None for result in results),
    )


async def knowledge_capture_tuning_baseline(req: KnowledgeBaseTuningBaselineRequest) -> KnowledgeBaseTuningBaselineResponse:
    user = bind_user_id(req.user_id, self_only=True)
    _require_kb_access(user, req.kb_id)
    run = await _run_tuning_queries(user, req.kb_id, req.options, req.cases)
    baseline = TuningBaseline(id=random_uuid(), captured_at=datetime.now(timezone.utc), run=run)
    database_client.set(baseline_key(user, req.kb_id), baseline.model_dump(mode="json"))
    return KnowledgeBaseTuningBaselineResponse(baseline=baseline)


async def knowledge_compare_tuning(req: KnowledgeBaseTuningCompareRequest) -> KnowledgeBaseTuningCompareResponse:
    user = bind_user_id(req.user_id, self_only=True)
    candidate_kb_id = req.candidate_kb_id or req.kb_id
    _require_kb_access(user, candidate_kb_id)
    baseline = knowledge_get_tuning_baseline(user, req.kb_id).baseline
    if baseline is None or baseline.id != req.baseline_id:
        raise HTTPException(409, "The tuning baseline changed. Reload it before comparing.")
    cases = [result.case for result in baseline.run.results]
    candidate = await _run_tuning_queries(user, candidate_kb_id, req.options, cases)
    return KnowledgeBaseTuningCompareResponse(baseline_id=baseline.id, candidate_kb_id=candidate_kb_id, candidate=candidate)


async def knowledge_retrieval_picture(req: KnowledgeBasePictureRetrievalRequest = Body()):
    _require_kb_access(req.user_id, req.kb_id)
    if req.user_id is None or len(req.user_id.strip()) == 0:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "user_id must be provided")

    if req.kb_id is None or len(req.kb_id.strip()) == 0:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "kb_id must be provided")
        
    if req.picture_url is None and req.picture_data is None:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "picture_url or picture_data must be provided ")

    total_chunk_len = 0
    total_chunk_list = []

    if req.picture_url is not None:
        query = req.picture_url
    else:
        picture_data = req.picture_data or ""
        if "," in picture_data and picture_data.strip().startswith("data:image/"):
            picture_data = picture_data.split(",", 1)[1]
        query = base64.b64decode(picture_data)

    knowledge_db = _get_knowledge_db(req.user_id)
    if knowledge_db:
        # 判断是文字搜图还是图搜图
        normalized_top_k = _normalize_positive_int(req.top_k, top_k)
        normalized_threshold = _normalize_float(req.retrieval_threshold, retrieval_threshold)
        metadata_filter = _normalize_metadata_filter(req.metadata)
        chunk_list = knowledge_db.knn_picture_search(query, k=normalized_top_k, retrieval_threshold = normalized_threshold, doc_ids=req.doc_ids,
                                                     kb_id=req.kb_id, knowledge_base=req.kb_id, retrieval_type=retrieval_type,
                                                     metadata=metadata_filter)

        for chunk in chunk_list:
            reference = chunk.dict() if isinstance(chunk, Chunk) else chunk
            total_chunk_len += len(reference.get("content") or "")
            total_chunk_list.append(reference)

    logger.debug(f"total_chunk_list -------- {total_chunk_list}")
    await run_in_threadpool(record_activity, req.user_id, knowledge_base=(req.user_id, req.kb_id), kb_calls=1)
    return KnowledgeBaseRetrievalResponse(result_code=KBOperResultCode.KB_RESULT_CODE_SUCCESS,
                                          result_message=f'knowledge retrieval success',
                                          reference_list=total_chunk_list, reference_len=total_chunk_len)


async def knowledge_snapshot(req: KnowledgeBaseSnapshot = Body()):
    _require_kb_access(req.user_id, req.kb_id)
    logger.debug(f"snapshot req -------- {req}")
    if req.kb_id is None:
        raise_http_exception(KBOperResultCode.KB_RESULT_CODE_INVALID_INPUT,
                             "user_id must be provided, kb_id must have only one value", )
    knowledge_db = _get_knowledge_db(req.user_id)
    res = knowledge_db.index_snapshot(req.kb_id, req.doc_ids, req.fields)
    return res
