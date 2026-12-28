from src.api.security import AuthorizedRoute
from fastapi import APIRouter

from src.api import get_settings_api, update_settings_api
from src.api.sys_api.settings_api import get_public_brand_api


router = APIRouter(route_class=AuthorizedRoute, include_in_schema=False)

router.get("/get")(get_settings_api)
router.get("/brand")(get_public_brand_api)
router.put("/update")(update_settings_api)
