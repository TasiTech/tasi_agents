import asyncio
from fastapi import WebSocket
from src.common.utils import random_uuid
from src.apps import BiStreamingApp


async def bi_streaming_chat_api(ws: WebSocket):
    await ws.accept()
    app = BiStreamingApp(ws=ws)
    app.user_id = ws.state.user["user_id"]
    await app.run()
