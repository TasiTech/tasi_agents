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

MODULE_PATH = "src.agent.agents_manager"
SOURCE_FILE = "src/agent/agents_manager.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['AgentsManager']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1}, {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1}, {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1}, {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1}, {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1}, {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1}, {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1}, {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1}, {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_agentsmanager___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.__init__', {'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0001_agentsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_agentsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_agentsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_agentsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.__init__', 'is_async': False, 'signature': '(self, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_agentsmanager_create_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.create_agent', {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1})


def test_behavior_positive_1__0002_agentsmanager_create_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_agentsmanager_create_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_agentsmanager_create_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_agentsmanager_create_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.create_agent', 'is_async': False, 'signature': '(cls, agent_config: Dict, user_id: str, session_id: str, args: Dict)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_agentsmanager__sanitize_agent_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager._sanitize_agent_config', {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0003_agentsmanager__sanitize_agent_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_agentsmanager__sanitize_agent_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_agentsmanager__sanitize_agent_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_agentsmanager__sanitize_agent_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._sanitize_agent_config', 'is_async': False, 'signature': '(agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_agentsmanager__load_builtin_agent_defaults() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager._load_builtin_agent_defaults', {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0004_agentsmanager__load_builtin_agent_defaults() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_agentsmanager__load_builtin_agent_defaults() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_agentsmanager__load_builtin_agent_defaults() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_agentsmanager__load_builtin_agent_defaults() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._load_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_agentsmanager__merge_builtin_agent_defaults() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager._merge_builtin_agent_defaults', {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1})


def test_behavior_positive_1__0005_agentsmanager__merge_builtin_agent_defaults() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_agentsmanager__merge_builtin_agent_defaults() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_agentsmanager__merge_builtin_agent_defaults() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_agentsmanager__merge_builtin_agent_defaults() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._merge_builtin_agent_defaults', 'is_async': False, 'signature': '(self, config_key: str, agent_config: Dict) -> Dict', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_agentsmanager__validate_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager._validate_agent', {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0006_agentsmanager__validate_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_agentsmanager__validate_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_agentsmanager__validate_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_agentsmanager__validate_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager._validate_agent', 'is_async': False, 'signature': '(self, agent_config: Dict) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_agentsmanager_load_agent_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.load_agent_config', {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1})


def test_behavior_positive_1__0007_agentsmanager_load_agent_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_agentsmanager_load_agent_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_agentsmanager_load_agent_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_agentsmanager_load_agent_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent_config', 'is_async': False, 'signature': '(self, agent_name: str) -> Optional[Dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_agentsmanager_load_all_agents_configs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.load_all_agents_configs', {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1})


def test_behavior_positive_1__0008_agentsmanager_load_all_agents_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_agentsmanager_load_all_agents_configs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_agentsmanager_load_all_agents_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_agentsmanager_load_all_agents_configs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents_configs', 'is_async': False, 'signature': '(self) -> Dict[str, Dict]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_agentsmanager_load_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.load_agent', {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1})


def test_behavior_positive_1__0009_agentsmanager_load_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_agentsmanager_load_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_agentsmanager_load_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_agentsmanager_load_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_agent', 'is_async': False, 'signature': '(self, agent_name: str, user_id: str, session_id: str, args: Dict) -> Optional[Agent]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_agentsmanager_load_all_agents() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.load_all_agents', {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1})


def test_behavior_positive_1__0010_agentsmanager_load_all_agents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_agentsmanager_load_all_agents() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_agentsmanager_load_all_agents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_agentsmanager_load_all_agents() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.load_all_agents', 'is_async': False, 'signature': '(self) -> Dict[str, Agent]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_agentsmanager_save_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.save_agent', {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1})


def test_behavior_positive_1__0011_agentsmanager_save_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_agentsmanager_save_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_agentsmanager_save_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_agentsmanager_save_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.save_agent', 'is_async': False, 'signature': '(self, agent_config: Dict, agent_name: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_agentsmanager_delete_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'AgentsManager.delete_agent', {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1})


def test_behavior_positive_1__0012_agentsmanager_delete_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_agentsmanager_delete_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_agentsmanager_delete_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_agentsmanager_delete_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'AgentsManager.delete_agent', 'is_async': False, 'signature': '(self, agent_name: str)', 'occurrence': 1}, variant=2)
