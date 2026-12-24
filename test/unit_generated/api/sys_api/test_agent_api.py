from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.api.sys_api.agent_api"
SOURCE_FILE = "src/api/sys_api/agent_api.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['GetAgentsResponse', 'CreateAgentsRequest', 'DeleteAgentsRequest', 'GenerateWorkflowRequest', 'GenerateWorkflowResponse', 'AgentSettingsResponse', 'UpdateAgentSettingsRequest', 'GetMcpsResponse', 'GetToolsResponse', 'UpdateMcpConfigsRequest', 'DeleteMcpsRequest', 'GetSkillsResponse', 'DeleteSkillsRequest', 'UploadSkillsRequest', 'UploadSkillsResponse', '_agent_default_max_iterations', '_coerce_optional_int_setting', '_coerce_optional_float_setting', '_resolved_agent_settings', '_normalize_agent_settings_patch', '_apply_agent_settings_patch', '_extract_json_object', '_escape_json_string_control_chars', '_workflow_designer_query', 'get_agents_api', 'create_agents_api', 'update_agents_api', 'delete_agents_api', 'generate_workflow_api', 'get_agent_settings_api', 'update_agent_settings_api', 'get_mcps_api', 'get_tools_api', 'update_mcp_configs_api', 'get_skills_api', 'delete_skills_api', 'upload_skills_api']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': '_agent_default_max_iterations', 'is_async': False, 'signature': '(agent_config: Dict[str, Any]) -> int', 'occurrence': 1}, {'qualname': '_coerce_optional_int_setting', 'is_async': False, 'signature': '(settings: Dict[str, Any], key: str, *, min_value: int, max_value: int) -> Optional[int]', 'occurrence': 1}, {'qualname': '_coerce_optional_float_setting', 'is_async': False, 'signature': '(settings: Dict[str, Any], key: str, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, {'qualname': '_resolved_agent_settings', 'is_async': False, 'signature': '(agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_normalize_agent_settings_patch', 'is_async': False, 'signature': '(settings: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_apply_agent_settings_patch', 'is_async': False, 'signature': '(agent_config: Dict[str, Any], patch: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_extract_json_object', 'is_async': False, 'signature': '(text: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': '_escape_json_string_control_chars', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': '_workflow_designer_query', 'is_async': False, 'signature': '(req: GenerateWorkflowRequest) -> str', 'occurrence': 1}, {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1}, {'qualname': 'generate_workflow_api', 'is_async': True, 'signature': "(req: Annotated[GenerateWorkflowRequest, 'GenerateWorkflowRequest description'])", 'occurrence': 1}, {'qualname': 'get_agent_settings_api', 'is_async': True, 'signature': '(user_id: str, agent_name: str)', 'occurrence': 1}, {'qualname': 'update_agent_settings_api', 'is_async': True, 'signature': "(req: Annotated[UpdateAgentSettingsRequest, 'UpdateAgentSettingsRequest description'])", 'occurrence': 1}, {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'get_tools_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1}, {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1}, {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_agents_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_agents_api', {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0001_get_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_agents_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_create_agents_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'create_agents_api', {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0002_create_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_create_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_create_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_create_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'create_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_update_agents_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'update_agents_api', {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0003_update_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_update_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_update_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_update_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_agents_api', 'is_async': True, 'signature': "(req: Annotated[CreateAgentsRequest, 'CreateAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_delete_agents_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_agents_api', {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0004_delete_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_delete_agents_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_delete_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_delete_agents_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_agents_api', 'is_async': True, 'signature': "(req: Annotated[DeleteAgentsRequest, 'DeleteAgentsRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_get_mcps_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_mcps_api', {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0005_get_mcps_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_get_mcps_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_get_mcps_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_get_mcps_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_mcps_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_update_mcp_configs_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'update_mcp_configs_api', {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0006_update_mcp_configs_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_update_mcp_configs_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_update_mcp_configs_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_update_mcp_configs_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'update_mcp_configs_api', 'is_async': True, 'signature': "(req: Annotated[UpdateMcpConfigsRequest, 'UpdateMcpConfigsRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_get_skills_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_skills_api', {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1})


def test_behavior_positive_1__0007_get_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_get_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_get_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_get_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_skills_api', 'is_async': True, 'signature': '(user_id: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_delete_skills_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delete_skills_api', {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1})


def test_behavior_positive_1__0008_delete_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_delete_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_delete_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_delete_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delete_skills_api', 'is_async': True, 'signature': "(req: Annotated[DeleteSkillsRequest, 'DeleteSkillsRequest description'])", 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_upload_skills_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'upload_skills_api', {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1})


def test_behavior_positive_1__0009_upload_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_upload_skills_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_upload_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_upload_skills_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'upload_skills_api', 'is_async': True, 'signature': '(data: Annotated[str, Form(...)], files: List[UploadFile] = File(...))', 'occurrence': 1}, variant=2)
