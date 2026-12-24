
from src.api.security import AuthorizedRoute
from fastapi import APIRouter
from src.api import (get_agents_api, 
                     create_agents_api, 
                     update_agents_api, 
                     delete_agents_api,
                     generate_workflow_api,
                     get_agent_settings_api,
                     update_agent_settings_api,
                     get_mcps_api, 
                     get_tools_api,
                     update_mcp_configs_api,
                     get_skills_api,
                     delete_skills_api,
                     upload_skills_api)

router = APIRouter(route_class=AuthorizedRoute)
from src.api.sys_api.catalog_api import router as catalog_router
from src.api.sys_api.mcp_oauth_api import router as oauth_router
router.include_router(catalog_router)
router.include_router(oauth_router)

router.get("/get_agents")(get_agents_api)
router.post("/create_agents")(create_agents_api)
router.put("/update_agents")(update_agents_api)
router.delete("/delete_agents")(delete_agents_api)
router.post("/generate_workflow")(generate_workflow_api)
router.get("/get_agent_settings")(get_agent_settings_api)
router.put("/update_agent_settings")(update_agent_settings_api)
router.get("/get_mcps")(get_mcps_api)
router.get("/get_tools")(get_tools_api)
router.put("/update_mcp_configs")(update_mcp_configs_api)
router.get("/get_skills")(get_skills_api)
router.delete("/delete_skills")(delete_skills_api)
router.post("/upload_skills")(upload_skills_api)
