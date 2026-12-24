from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api import get_llms_api, update_llm_configs_api


router = APIRouter(route_class=AuthorizedRoute)

router.get("/get_llms", include_in_schema=False)(get_llms_api)
router.put("/update_llm_configs")(update_llm_configs_api)
