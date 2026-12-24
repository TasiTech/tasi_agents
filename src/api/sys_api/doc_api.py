import os
import json
import requests
import hashlib
from functools import partial
from pydantic import BaseModel
from typing import Annotated, Optional, Dict, List, Any
from fastapi import BackgroundTasks, File, UploadFile, Body, status, HTTPException, Depends

from src.common import logger, DocumentOperResultCode, database_client, g_config, S3Conn, random_uuid
from src.api.base_api import raise_http_exception, BaseResponse
from src.agent.tools.workspace_paths import get_user_workspace_subdir
from src.common.session_documents import add_docs_to_session_context, SessionContextAddResponse
from src.doc_processor.parser.image_parser import is_image_document

doc_config = g_config.get("document", {})

class UploadDocRequest(BaseModel):
    user_id: str
    doc_version: Optional[str] = ""

class UploadDocResponse(BaseResponse):
    doc_ids: List[str] = []

class DocRequest(BaseModel):
    user_id: str
    doc_id:str

class DocInfosResponse(BaseResponse):
    doc_infos: Dict[str, Dict] = {}

class DocInfoResponse(BaseResponse):
    doc_info: Dict = {}

class SessionContextAddRequest(BaseModel):
    user_id: str
    session_id: str
    doc_ids: List[str]
    attachments: Optional[List[Dict[str, Any]]] = None

async def upload_doc(data: Annotated[str, Body()], files: List[UploadFile] = File(...)):
    """
    Uploads a document to the knowledge base.

    Args:
        data (str): The raw data of the document.
        files (List[UploadFile], optional): The list of files to upload. Defaults to File(...).
        user_org (UserOrg, optional): The user organization. Defaults to Depends(get_current_user_org).

    Returns:
        UploadDocResponse: The response containing the result code, message, and document IDs.

    """

    try:
        doc_ids = []
        logger.debug(f"upload_doc data {data}")
        # Pydantic V2 replacement for parse_raw
        req = UploadDocRequest.model_validate_json(data)
        doc_version = (req.doc_version or "").strip()
        from src.agent import vm
        if vm.required():
            from src.agent.vm import attachments
            try:
                ids = await attachments.upload(req, files, doc_config.get("doc_store_mode", "local"))
                return UploadDocResponse(result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS,
                                         result_message="VM files uploaded", doc_ids=ids)
            except HTTPException:
                raise
            except Exception as exc:
                raise HTTPException(503, "VM attachment storage unavailable") from exc

        for file in files:
            # to do download doc
            logger.debug(f"upload_doc filename: {file.filename}")
            file_name = os.path.basename(file.filename)

            file_bucket = req.user_id + "_docs"
            file_bucket = file_bucket.lower()
            logger.debug(f"file_name {file_name} file_bucket {file_bucket}")

            file_buffer = await file.read()

            md5_hash = hashlib.md5()
            md5_hash.update(file_buffer)
            hex_digest = md5_hash.hexdigest()

            # Update the hash object with the encoded string
            doc_store_mode = doc_config.get("doc_store_mode", "local")

            if doc_store_mode == "local":
                workspace_docs_dir = get_user_workspace_subdir(req.user_id, "docs", create=True)
                if workspace_docs_dir is not None:
                    file_full_path = workspace_docs_dir / file_name
                else:
                    local_doc_store = doc_config.get("local_doc_store", "./data/doc_store/")
                    if not os.path.exists(local_doc_store):
                        os.makedirs(local_doc_store)
                    file_path = os.path.join(local_doc_store, file_bucket)
                    if not os.path.exists(file_path):
                        os.makedirs(file_path)
                    file_full_path = os.path.join(file_path, file_name)
                with open(file_full_path, "wb") as f:
                    f.write(file_buffer)
                file_location = str(file_full_path)
            else:
                s3_client = S3Conn()
                if s3_client.obj_exist(file_bucket, file_name):
                    s3_client.rm(file_bucket, file_name)
                if not s3_client.put(file_bucket, file_name, file_buffer):
                    raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_CREATE_FAILED,
                                        f"upload doc {file_name}  to store failed")

                file_location = os.path.join(file_bucket, file_name)

            logger.debug(f"file_location {file_location}")
            logger.debug(f"file_bucket {file_bucket}")

            doc_id = random_uuid()
            doc_info = {
                "doc_name": file_name,
                "doc_type": "image" if is_image_document(file_name) else "document",
                "content_type": file.content_type or "",
                "doc_store_mode": doc_store_mode,
                "doc_location": file_location,
                "size": file.size or len(file_buffer),
                "doc_hash": hex_digest,
                "doc_version": doc_version,
                "user_id": req.user_id,
                "doc_id": doc_id
            }

            logger.debug(f"doc_info {doc_info}")

            database_client.hset(f"documents_{req.user_id}", doc_id, json.dumps(doc_info))
            logger.debug(f"document {doc_id} info saved to redis")
            if doc_id is None:
                raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_CREATE_FAILED,
                                     f"upload doc {file_name} failed")

            doc_ids.append(doc_id)
        return UploadDocResponse(result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS,
                                 result_message=f"upload doc start", doc_ids=doc_ids)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_CREATE_FAILED, f"upload doc failed: {str(e)}",
                             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

async def doc_list(user_id:str):
    """
    Lists documents in the knowledge base.

    Returns:
        A list of documents with their details.
    """
    if user_id is None or user_id.strip() == "":
        raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_INVALID_PARAMETER,
                             "user_id is required", status_code=status.HTTP_400_BAD_REQUEST)
        
    doc_infos_raw = database_client.hgetall(f"documents_{user_id}")
    logger.debug(f"doc_list raw doc_infos for user {user_id}: {doc_infos_raw}")
    doc_infos = {}
    if doc_infos_raw:
        for k, v in doc_infos_raw.items():
            if isinstance(v, bytes):
                v = v.decode('utf-8')
            if isinstance(v, str):
                try:
                    doc_infos[k] = json.loads(v)
                except json.JSONDecodeError:
                    logger.error(f"Failed to decode json for doc {k}: {v}")
                    doc_infos[k] = {} # Or handle error appropriately
            else:
                 doc_infos[k] = v

    return DocInfosResponse(doc_infos=doc_infos, result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS,
                     result_message="document list retrieved successfully")
        
async def doc_info(req: DocRequest = Depends()):
    """
    Gets the status of a document processing.

    Args:
        doc_id (str): The ID of the document.

    Returns:
        The status of the document processing.
    """
    try:
        doc_info = database_client.hget(f"documents_{req.user_id}", req.doc_id)
    except Exception as e:
        logger.exception(f"failed to get document {req.doc_id} for user {req.user_id}")
        raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_GET_INFO_FAILED,
                             f"get doc info failed: {str(e)}",
                             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    if not doc_info:
        raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
                             f"Document {req.doc_id} not found", status_code=status.HTTP_404_NOT_FOUND)
        
    logger.debug(f"doc_info raw: {doc_info} {type(doc_info)}")
    if isinstance(doc_info, str):
        doc_info = json.loads(doc_info)
    return DocInfoResponse(result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS, result_message="document info retrieved successfully", doc_info=doc_info)

async def add_session_context(req: SessionContextAddRequest = Body(...)) -> SessionContextAddResponse:
    from src.agent import vm
    if vm.required():
        from src.agent.vm import attachments
        from starlette.concurrency import run_in_threadpool
        return await run_in_threadpool(attachments.bind, req)
    try:
        return add_docs_to_session_context(
            user_id=req.user_id,
            session_id=req.session_id,
            doc_ids=req.doc_ids,
            attachments=req.attachments or [],
        )
    except Exception as e:
        logger.exception("Failed to add documents to session context")
        raise_http_exception(
            DocumentOperResultCode.DOCUMENT_RESULT_CODE_CREATE_FAILED,
            f"add documents to session context failed: {str(e)}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

async def delete_doc(req: DocRequest = Depends()):
    """
    Deletes a document by its ID.

    Args:
        doc_id (str): The ID of the document to delete.

    Returns:
        A response indicating the result of the deletion.
    """
    doc_info = database_client.hget(f"documents_{req.user_id}", req.doc_id)
    logger.debug(f"delete_doc doc_info: {doc_info} {type(doc_info)}")
    if not doc_info:
        raise_http_exception(DocumentOperResultCode.DOCUMENT_RESULT_CODE_NOT_FOUND,
                             f"Document {req.doc_id} not found", status_code=status.HTTP_404_NOT_FOUND)
    if isinstance(doc_info, str):
        doc_info = json.loads(doc_info)

    doc_store_mode = doc_info.get("doc_store_mode", "")
    logger.debug(f"delete_doc doc_store_mode: {doc_store_mode}")
    if doc_store_mode == "s3":
        doc_location = doc_info.get("doc_location", "")
        bucket, fnm = os.path.split(doc_location)
        s3_client = S3Conn()
        if s3_client.obj_exist(bucket, fnm):
            s3_client.rm(bucket, fnm)
    elif doc_store_mode == "local":
        doc_location = doc_info.get("doc_location", "")
        logger.debug(f"delete local file_location: {doc_location}")
        if os.path.exists(doc_location):
            logger.debug(f"delete local file {doc_location}")
            os.remove(doc_location)
    
    database_client.hdel(f"documents_{doc_info.get('user_id', '')}", req.doc_id)
    return BaseResponse(result_code=DocumentOperResultCode.DOCUMENT_RESULT_CODE_SUCCESS,
                        result_message=f"Document {req.doc_id} deleted successfully")
