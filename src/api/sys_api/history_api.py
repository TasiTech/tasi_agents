from typing import Annotated, Any, Dict, List, Optional

from fastapi import HTTPException, status
from pydantic import Field

from src.api.security import bind_user_id
from src.common.conversation_branch import branch_points, fork
from src.common.conversation_projects import detach_session, inherit_project

from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.common.constants import ConversationOperResultCode
from src.common.history import (
    append_history_record,
    delete_history_records,
    list_history_sessions,
    load_history_records,
)


class AppendHistoryRequest(BaseRequest):
    record_type: str
    text: Any
    session_id: str = ""
    agent_name: str = ""
    source: str = ""
    extra: Optional[Dict[str, Any]] = None


class DeleteHistoryRequest(BaseRequest):
    session_id: str = ""
    keep_project: bool = False


class BranchRequest(BaseRequest):
    session_id: str = Field(min_length=1, max_length=256)
    message_id: str = Field(min_length=1, max_length=256)
    include_artifacts: bool = False


def get_branch_points(session_id: str, user_id: str = "", before: str = ""):
    user = bind_user_id(user_id, self_only=True)
    try:
        return branch_points(user, session_id, before)
    except KeyError as exc:
        raise HTTPException(404, "Conversation not found") from exc


def fork_conversation(req: BranchRequest):
    user = bind_user_id(req.user_id, self_only=True)
    try:
        session_id = fork(user, req.session_id, req.message_id, req.include_artifacts)
        inherit_project(user, req.session_id, session_id)
        return {"session_id": session_id}
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, "Invalid branch message or timestamp") from exc


class LoadHistoryResponse(BaseResponse):
    records: List[Dict[str, Any]] = []


class HistorySessionsResponse(BaseResponse):
    sessions: List[str] = []


class DeleteHistoryResponse(BaseResponse):
    deleted_count: int = 0


def _require_user_id(user_id: Optional[str]) -> str:
    normalized_user_id = (user_id or "").strip()
    if not normalized_user_id:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            "user_id is required",
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return normalized_user_id


async def append_history_api(req: Annotated[AppendHistoryRequest, "AppendHistoryRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        append_history_record(
            req.record_type,
            req.text,
            user_id=user_id,
            session_id=req.session_id,
            agent_name=req.agent_name,
            source=req.source,
            extra=req.extra,
        )
        return BaseResponse(
            result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
            result_message="History appended successfully",
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_CREATE_FAILED,
            f"Failed to append history: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def get_history_api(user_id: str, session_id: str = "", limit: Optional[int] = 100):
    try:
        normalized_user_id = _require_user_id(user_id)
        records = load_history_records(
            user_id=normalized_user_id,
            session_id=session_id,
            limit=limit,
        )
        return LoadHistoryResponse(
            records=records,
            result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
            result_message="Success",
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_GET_INFO_FAILED,
            f"Failed to get history: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def get_history_sessions_api(user_id: str):
    try:
        normalized_user_id = _require_user_id(user_id)
        sessions = list_history_sessions(user_id=normalized_user_id)
        return HistorySessionsResponse(
            sessions=sessions,
            result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
            result_message="Success",
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_GET_INFO_FAILED,
            f"Failed to list history sessions: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def delete_history_api(req: Annotated[DeleteHistoryRequest, "DeleteHistoryRequest description"]):
    try:
        user_id = _require_user_id(req.user_id)
        deleted_count = delete_history_records(
            user_id=user_id,
            session_id=req.session_id,
        )
        if req.session_id and not req.keep_project:
            detach_session(user_id, req.session_id)
        return DeleteHistoryResponse(
            deleted_count=deleted_count,
            result_code=ConversationOperResultCode.CONVERSATION_RESULT_CODE_SUCCESS,
            result_message="History deleted successfully",
        )
    except HTTPException as e:
        raise e
    except ValueError as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_DELETE_FAILED,
            str(e),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    except Exception as e:
        raise_http_exception(
            ConversationOperResultCode.CONVERSATION_RESULT_CODE_DELETE_FAILED,
            f"Failed to delete history: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
