from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api import get_settings_api, update_settings_api


router = APIRouter(route_class=AuthorizedRoute, include_in_schema=False)

router.get("/get")(get_settings_api)
router.put("/update")(update_settings_api)
