from fastapi import Query, WebSocket

from src.apps.constants import DEFAULT_AGENT_NAME
from src.apps.gpt_realtime_app import GptRealtimeApp


async def gpt_realtime_chat_api(
    ws: WebSocket,
    model: str = Query(default=DEFAULT_AGENT_NAME),
    user_id: str | None = Query(default=None),
    session_id: str | None = Query(default=None),
):
    await ws.accept()
    try:
        app = GptRealtimeApp(ws=ws, model=model, user_id=user_id, session_id=session_id)
        await app.run()
    except PermissionError:
        from src.agent import vm
        if not vm.required():
            raise
        await ws.close(code=4403, reason="Tool-enabled realtime Agents require VM chat")
