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

MODULE_PATH = "src.cli.local_backend"
SOURCE_FILE = "src/cli/local_backend.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['DesktopLocalBackend']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_desktoplocalbackend__kb_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend._kb_api', {'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0001_desktoplocalbackend__kb_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_desktoplocalbackend__kb_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_desktoplocalbackend__kb_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_desktoplocalbackend__kb_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._kb_api', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_desktoplocalbackend__serialize_result() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend._serialize_result', {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0002_desktoplocalbackend__serialize_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_desktoplocalbackend__serialize_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_desktoplocalbackend__serialize_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_desktoplocalbackend__serialize_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._serialize_result', 'is_async': False, 'signature': '(result: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_desktoplocalbackend__error_result() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend._error_result', {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_desktoplocalbackend__error_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_desktoplocalbackend__error_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_desktoplocalbackend__error_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_desktoplocalbackend__error_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._error_result', 'is_async': False, 'signature': '(exc: Exception) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_desktoplocalbackend__run_api() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend._run_api', {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_desktoplocalbackend__run_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_desktoplocalbackend__run_api() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_desktoplocalbackend__run_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_desktoplocalbackend__run_api() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend._run_api', 'is_async': False, 'signature': '(self, coroutine: Any) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_desktoplocalbackend_get_agents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.get_agents', {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0005_desktoplocalbackend_get_agents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_desktoplocalbackend_get_agents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_desktoplocalbackend_get_agents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_desktoplocalbackend_get_agents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_agents', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_desktoplocalbackend_create_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.create_agent', {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_desktoplocalbackend_create_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_desktoplocalbackend_create_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_desktoplocalbackend_create_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_desktoplocalbackend_create_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_desktoplocalbackend_update_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.update_agent', {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0007_desktoplocalbackend_update_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_desktoplocalbackend_update_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_desktoplocalbackend_update_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_desktoplocalbackend_update_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str, agent_config: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_desktoplocalbackend_delete_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.delete_agent', {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0008_desktoplocalbackend_delete_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_desktoplocalbackend_delete_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_desktoplocalbackend_delete_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_desktoplocalbackend_delete_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_agent', 'is_async': False, 'signature': '(self, user_id: str, agent_name: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_desktoplocalbackend_get_mcps() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.get_mcps', {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0009_desktoplocalbackend_get_mcps() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_desktoplocalbackend_get_mcps() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_desktoplocalbackend_get_mcps() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_desktoplocalbackend_get_mcps() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_mcps', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_desktoplocalbackend_update_mcp_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.update_mcp_configs', {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0010_desktoplocalbackend_update_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_desktoplocalbackend_update_mcp_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_desktoplocalbackend_update_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_desktoplocalbackend_update_mcp_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_mcp_configs', 'is_async': False, 'signature': '(self, user_id: str, mcp_configs: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_desktoplocalbackend_get_llms() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.get_llms', {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0011_desktoplocalbackend_get_llms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_desktoplocalbackend_get_llms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_desktoplocalbackend_get_llms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_desktoplocalbackend_get_llms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_llms', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_desktoplocalbackend_update_llm_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.update_llm_configs', {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0012_desktoplocalbackend_update_llm_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_desktoplocalbackend_update_llm_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_desktoplocalbackend_update_llm_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_desktoplocalbackend_update_llm_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.update_llm_configs', 'is_async': False, 'signature': '(self, user_id: str | None, llms: Dict[str, Any]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_desktoplocalbackend_get_skills() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.get_skills', {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0013_desktoplocalbackend_get_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_desktoplocalbackend_get_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_desktoplocalbackend_get_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_desktoplocalbackend_get_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.get_skills', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_desktoplocalbackend_delete_skill() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.delete_skill', {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0014_desktoplocalbackend_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_desktoplocalbackend_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_desktoplocalbackend_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_desktoplocalbackend_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_skill', 'is_async': False, 'signature': '(self, user_id: str, skill_dir: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_desktoplocalbackend_list_docs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.list_docs', {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0015_desktoplocalbackend_list_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_desktoplocalbackend_list_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_desktoplocalbackend_list_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_desktoplocalbackend_list_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_docs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_desktoplocalbackend_delete_doc() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.delete_doc', {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0016_desktoplocalbackend_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_desktoplocalbackend_delete_doc() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_desktoplocalbackend_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_desktoplocalbackend_delete_doc() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc', 'is_async': False, 'signature': '(self, user_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_desktoplocalbackend_upload_docs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.upload_docs', {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0017_desktoplocalbackend_upload_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_desktoplocalbackend_upload_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_desktoplocalbackend_upload_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_desktoplocalbackend_upload_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_docs', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_desktoplocalbackend_upload_skills() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.upload_skills', {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0018_desktoplocalbackend_upload_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_desktoplocalbackend_upload_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_desktoplocalbackend_upload_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_desktoplocalbackend_upload_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.upload_skills', 'is_async': False, 'signature': '(self, user_id: str, file_paths: Iterable[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_desktoplocalbackend_list_kbs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.list_kbs', {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0019_desktoplocalbackend_list_kbs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_desktoplocalbackend_list_kbs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_desktoplocalbackend_list_kbs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_desktoplocalbackend_list_kbs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.list_kbs', 'is_async': False, 'signature': '(self, user_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_desktoplocalbackend_create_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.create_kb', {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0020_desktoplocalbackend_create_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_desktoplocalbackend_create_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_desktoplocalbackend_create_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_desktoplocalbackend_create_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.create_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_desktoplocalbackend_delete_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.delete_kb', {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0021_desktoplocalbackend_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_desktoplocalbackend_delete_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_desktoplocalbackend_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_desktoplocalbackend_delete_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_desktoplocalbackend_kb_docs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.kb_docs', {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0022_desktoplocalbackend_kb_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_desktoplocalbackend_kb_docs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_desktoplocalbackend_kb_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_desktoplocalbackend_kb_docs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_docs', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_desktoplocalbackend_add_docs_to_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.add_docs_to_kb', {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0023_desktoplocalbackend_add_docs_to_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_desktoplocalbackend_add_docs_to_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_desktoplocalbackend_add_docs_to_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_desktoplocalbackend_add_docs_to_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.add_docs_to_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_ids: list[str], start_ends: dict[str, list[int]] | None = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_desktoplocalbackend_kb_tasks_info() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.kb_tasks_info', {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0024_desktoplocalbackend_kb_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_desktoplocalbackend_kb_tasks_info() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_desktoplocalbackend_kb_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_desktoplocalbackend_kb_tasks_info() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.kb_tasks_info', 'is_async': False, 'signature': '(self, user_id: str, task_ids: list[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_desktoplocalbackend_delete_doc_from_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.delete_doc_from_kb', {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0025_desktoplocalbackend_delete_doc_from_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_desktoplocalbackend_delete_doc_from_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_desktoplocalbackend_delete_doc_from_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_desktoplocalbackend_delete_doc_from_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.delete_doc_from_kb', 'is_async': False, 'signature': '(self, user_id: str, kb_id: str, doc_id: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_desktoplocalbackend_search_kb() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.search_kb', {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1})


def test_behavior_positive_1__0026_desktoplocalbackend_search_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_desktoplocalbackend_search_kb() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_desktoplocalbackend_search_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_desktoplocalbackend_search_kb() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, query: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_desktoplocalbackend_search_kb_image() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.search_kb_image', {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1})


def test_behavior_positive_1__0027_desktoplocalbackend_search_kb_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_desktoplocalbackend_search_kb_image() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_desktoplocalbackend_search_kb_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_desktoplocalbackend_search_kb_image() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.search_kb_image', 'is_async': False, 'signature': "(self, *, user_id: str, kb_id: str, picture_data: str, top_k: int = 5, retrieval_type: str = 'rt_hybrid') -> Dict[str, Any]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_desktoplocalbackend_stream_interactive_chat() -> None:
    assert_function_snapshot(SOURCE_FILE, 'DesktopLocalBackend.stream_interactive_chat', {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1})


def test_behavior_positive_1__0028_desktoplocalbackend_stream_interactive_chat() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_desktoplocalbackend_stream_interactive_chat() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_desktoplocalbackend_stream_interactive_chat() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_desktoplocalbackend_stream_interactive_chat() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'DesktopLocalBackend.stream_interactive_chat', 'is_async': False, 'signature': '(self, req: AppRequestMessage)', 'occurrence': 1}, variant=2)
