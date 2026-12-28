from src.api.security import AuthorizedRoute
from fastapi import APIRouter
from src.api.sys_api.personalization_api import router as personalization_router
from src.api.sys_api.user_api import logout_user_api, refresh_user_session_api, reset_user_password_api, session_user_api

from src.api import (
    add_user_phone_api,
    delete_user_api,
    get_user_profile_api,
    list_users_api,
    login_user_api,
    register_user_api,
    update_user_profile_api,
)


router = APIRouter(route_class=AuthorizedRoute)
router.include_router(personalization_router)

router.post("/register")(register_user_api)
router.post("/login")(login_user_api)
router.get("/profile")(get_user_profile_api)
router.put("/profile")(update_user_profile_api)
router.post("/list")(list_users_api)
router.post("/phones")(add_user_phone_api)
router.post("/reset_password")(reset_user_password_api)
router.delete("/delete")(delete_user_api)
router.get("/session")(session_user_api)
router.post("/session/refresh", status_code=204)(refresh_user_session_api)
router.post("/logout")(logout_user_api)
