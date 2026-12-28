
from fastapi import BackgroundTasks, Body, File, Form, Header, Request, UploadFile, status, HTTPException
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool
from typing import Optional

from src.apps.interactive_app import InteractiveApp
from src.agent import vm
from src.agent.chat_routing import AUTO_AGENT, requested_name
from src.common.messages import AppRequestMessage
from src.common import logger

def _get_app_instance(req: AppRequestMessage):
    if vm.required(req.user_id) or requested_name(req.agent_name) == AUTO_AGENT:
        from src.agent.vm.routing import route_chat
        return route_chat(req)
    return InteractiveApp(req=req)

def _chat_with_app(req: AppRequestMessage, *, personalize=False):
    app = _get_app_instance(req)
    app.personalize = personalize
    yield from _stream_app(app)


def _stream_app(app):
    try:
        for chunk in app.run():
            yield chunk
    except GeneratorExit:
        logger.info("Client disconnected, cleaning up app resources.")
    except RuntimeError:
        if not vm.required() or not hasattr(app, "failure_message"):
            raise
        logger.warning("Direct VM chat ended before completion")
        yield app.failure_message()
    finally:
        app.close()

async def interact_chat_api(req: AppRequestMessage):
    from src.api.security import bind_user_id, current_user
    authenticated = current_user() is not None
    if authenticated or vm.required():
        req.user_id = bind_user_id(req.user_id, self_only=True)
    if vm.required(req.user_id):
        try:
            app = await run_in_threadpool(_get_app_instance, req)
        except PermissionError as exc:
            raise HTTPException(403, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(503, "Virtual machine service unavailable") from exc
        app.personalize = True
        return StreamingResponse(_stream_app(app), media_type="text/event-stream")
    try:
        return StreamingResponse(_chat_with_app(req, personalize=authenticated), media_type="text/event-stream")
    except Exception as e:
        logger.error(f"Error in interact_chat_api: {e}")
        raise HTTPException(status_code=500, detail=str(e))

