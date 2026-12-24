from typing import Annotated, Any, Dict, Optional

from fastapi import HTTPException, status
from pydantic import Field
from src.api.security import current_user, require_admin
from src.api.settings_security import clear_secrets, preserve_secrets, redact_config

from src.api.base_api import BaseRequest, BaseResponse, raise_http_exception
from src.common.config import normalize_llms_config, read_local_config, write_runtime_config
from src.common.constants import AgentOperatorResultCode


class GetLlmsResponse(BaseResponse):
    llms: Dict[str, Any]


class UpdateLlmsRequest(BaseRequest):
    llms: Dict[str, Any]
    clear_secrets: list[list[str]] = Field(default_factory=list)


def sanitize_llm_configs(llms: Dict[str, Any]) -> Dict[str, Any]:
    return normalize_llms_config(llms or {})


async def get_llms_api(user_id: Optional[str] = None):
    del user_id
    try:
        config = read_local_config()
        llms = config.get("llms", {}) or {}
        actor = current_user()
        if actor is not None and actor["role"] != "admin":
            visible = {name: {} for name in llms}
        else:
            visible = {
                name: redact_config(model, include_secret_placeholders=False)
                for name, model in sanitize_llm_configs(llms).items()
            }
        return GetLlmsResponse(
            llms=visible,
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Success",
        )
    except Exception:
        raise_http_exception(
            AgentOperatorResultCode.AGENT_RESULT_CODE_LIST_FAILED,
            "Failed to get llm settings",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


async def update_llm_configs_api(req: Annotated[UpdateLlmsRequest, "UpdateLlmsRequest description"]):
    try:
        require_admin()
        config = read_local_config()
        config["llms"] = preserve_secrets(sanitize_llm_configs(req.llms or {}), config.get("llms", {}))
        clear_secrets(config["llms"], req.clear_secrets)
        write_runtime_config(config)
        return BaseResponse(
            result_code=AgentOperatorResultCode.AGENT_RESULT_CODE_SUCCESS,
            result_message="Llm settings updated successfully",
        )
    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        raise_http_exception(
            AgentOperatorResultCode.AGENT_RESULT_CODE_UPDATE_FAILED,
            f"Failed to update llm settings: {e}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
