from src.api.security import AuthorizedRoute
from fastapi import APIRouter
from src.api import interact_chat_api
from src.api import bi_streaming_chat_api
from src.api import gpt_realtime_chat_api
router = APIRouter(route_class=AuthorizedRoute)
from src.api.chat_api.runtime_api import router as runtime_router
from src.api.chat_api.monitor_api import router as monitor_router
from src.api.chat_api.web_embed import router as embed_router
router.include_router(embed_router)
router.include_router(runtime_router)
router.include_router(monitor_router)

router.post("/interact_chat")(interact_chat_api)
router.websocket("/bi_streaming_chat")(bi_streaming_chat_api)
router.websocket("/gpt_realtime")(gpt_realtime_chat_api)
