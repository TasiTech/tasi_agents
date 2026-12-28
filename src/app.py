
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from src.api.security import AuthenticationMiddleware, AuthorizedRoute, ConfiguredCORSMiddleware
from src.agent.cron import CronServiceRegistry
from src.agent import vm
from src.agent.live_agent_queue import live_agent_queue
from src.audio import AudioClientFactory
from src.api import gpt_realtime_chat_api
from src.api.sys_api.user_api import ensure_default_admin_from_env, _read_user_store
from src.api.sys_api.team_api import router as team_router
from src.common.config import reload_global_config
from src.routers import kb, chat, doc, agent, history, llm, file, tasks, settings, user, sandbox
from src.startup_warmup import warmup_startup_dependencies

os.environ["LITELLM_LOG"] = "OFF"


@asynccontextmanager
async def lifespan(app: FastAPI):
    from src.api.execution_nodes import configured_nodes
    from src.common.data_base import RedisClient
    from src.api.sys_api.user_api import _get_user_db_client
    from src.common.log import apply_runtime_log_config

    apply_runtime_log_config(reload_global_config())
    mesh = configured_nodes()
    node_id = os.getenv("TASI_EXECUTION_NODE_ID", "")
    if (mesh or node_id) and not isinstance(_get_user_db_client(), RedisClient):
        raise RuntimeError("Multi-server execution requires shared Redis for authentication and node assignments")
    if mesh and node_id:
        raise RuntimeError("Configure this process as a gateway or an execution node")
    if (mesh or node_id) and vm.local_development():
        raise RuntimeError("Local development execution is restricted to standalone servers")
    if not any(user.get("role") == "admin" for user in _read_user_store().get("users", {}).values()):
        if ensure_default_admin_from_env() is None:
            raise RuntimeError("Provision an administrator using DEFAULT_ADMIN_PASSWORD")
    from src.agent.sandbox import sandbox_service
    if not mesh:
        if vm.docker_execution():
            # A worker upgrade invalidates previously composed images. Rebuild
            # from the selected archive before serving tools, never fall back.
            from src.agent.vm import settings as execution_settings, wire
            try:
                selected = execution_settings.execution().archive_id
                if selected:
                    wire.prepare_stored_image(selected)
            except (OSError, EOFError, ValueError, RuntimeError):
                import logging
                logging.getLogger(__name__).warning("Selected Docker image is unavailable. Check the controller and archive.")
        warmup_startup_dependencies()
        CronServiceRegistry.start_all()
        if not vm.required():
            live_agent_queue.start()
            sandbox_service.start_monitor()
    try:
        yield
    finally:
        from src.agent.runtime.service import run_service
        run_service.shutdown()
        sandbox_service.shutdown()
        AudioClientFactory.shutdown_all()
        CronServiceRegistry.stop_all()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.router.route_class = AuthorizedRoute
app.add_middleware(AuthenticationMiddleware)

app.add_middleware(
    ConfiguredCORSMiddleware,
    allow_credentials=True,  # 支持cookie跨域
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-CSRF-Token", "X-Tasi-Session"],
)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Pydantic's default response includes the submitted value (possibly a secret).
    return JSONResponse({"detail": [{"loc": error["loc"], "type": error["type"]}
                                    for error in exc.errors()]}, status_code=422, headers={"Cache-Control": "no-store"})


@app.exception_handler(HTTPException)
async def http_error(request: Request, exc: HTTPException):
    return JSONResponse({"detail": "Internal server error" if exc.status_code >= 500 else exc.detail},
                        status_code=exc.status_code, headers={"Cache-Control": "no-store", **(exc.headers or {})})

@app.get("/")
def read_root():
    return {"Hello": "我是它思智能机器人，欢迎使用我的服务！有什么我可以帮助您的吗？"}

app.include_router(kb.router, prefix="/kb", tags=["Knowledge Base"])
app.include_router(doc.router, prefix="/doc", tags=["Document Processing"])
app.include_router(file.router, prefix="/file", tags=["File"])
app.include_router(agent.router, prefix="/agent", tags=["Agent Management"])
app.include_router(llm.router, prefix="/llm", tags=["LLM Settings"])
app.include_router(settings.router, prefix="/settings", tags=["Settings"])
app.include_router(user.router, prefix="/user", tags=["User"])
app.include_router(history.router, prefix="/history", tags=["History"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(tasks.router, prefix="/tasks", tags=["Scheduled Tasks"])
app.include_router(sandbox.router, prefix="/sandbox", tags=["Sandbox Management"])
app.include_router(team_router, prefix="/teams", tags=["Teams"])
app.websocket("/v1/realtime")(gpt_realtime_chat_api)

if __name__ == "__main__":
    import argparse
    import uvicorn

    parser = argparse.ArgumentParser(description="TASI Agents API Server")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="绑定地址 (默认: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=10706, help="监听端口 (默认: 10706)")
    parser.add_argument("--reload", action="store_true", help="启用热重载 (开发模式)")
    parser.add_argument("--workers", type=int, default=1, help="工作进程数 (默认: 1)")
    args = parser.parse_args()
    try:
        vm.validate_bind(args.host)
    except ValueError as exc:
        parser.error(str(exc))

    reload_dirs = ["src"] if args.reload else None
    uvicorn.run(
        "src.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        reload_dirs=reload_dirs,
        workers=args.workers,
    )
