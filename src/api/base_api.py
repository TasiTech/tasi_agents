import logging
from fastapi import status, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict

class BaseRequest(BaseModel):
    user_id: Optional[str] = None

class BaseResponse(BaseModel):
    result_code: int
    result_message: Optional[str] = ""


def raise_http_exception(result_code, result_message, status_code=status.HTTP_400_BAD_REQUEST):
    resp = {
        "result_code": result_code,
        "result_message": result_message
    }
    logging.error(f'User operation failed: resp {resp}')
    if status_code >= 500:
        resp["result_message"] = "Internal server error"
    raise HTTPException(status_code=status_code, detail=resp)
