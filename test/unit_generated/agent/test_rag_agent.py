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

MODULE_PATH = "src.agent.rag_agent"
SOURCE_FILE = "src/agent/rag_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['RAGAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1}, {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_ragagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RAGAgent.__init__', {'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_ragagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_ragagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_ragagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_ragagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'RAGAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_ragagent__retrieve_references() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RAGAgent._retrieve_references', {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0002_ragagent__retrieve_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_ragagent__retrieve_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_ragagent__retrieve_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_ragagent__retrieve_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._retrieve_references', 'is_async': False, 'signature': '(self, query: str) -> List[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_ragagent__format_references() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RAGAgent._format_references', {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_ragagent__format_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_ragagent__format_references() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_ragagent__format_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_ragagent__format_references() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent._format_references', 'is_async': False, 'signature': '(reference_list: List[Dict[str, Any]]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_ragagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RAGAgent.generate', {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1})


def test_behavior_positive_1__0004_ragagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_ragagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_ragagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_ragagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_ragagent_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RAGAgent.from_config', {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1})


def test_behavior_positive_1__0005_ragagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_ragagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_ragagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_ragagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RAGAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'RAGAgent'", 'occurrence': 1}, variant=2)
