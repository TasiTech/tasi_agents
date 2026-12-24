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

MODULE_PATH = "src.agent.llm_agent"
SOURCE_FILE = "src/agent/llm_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['LLMAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_llmagent__without_knowledge_base_args() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LLMAgent._without_knowledge_base_args', {'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0001_llmagent__without_knowledge_base_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_llmagent__without_knowledge_base_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_llmagent__without_knowledge_base_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_llmagent__without_knowledge_base_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent._without_knowledge_base_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_llmagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LLMAgent.__init__', {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0002_llmagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_llmagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_llmagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_llmagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LLMAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_llmagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LLMAgent.generate', {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1})


def test_behavior_positive_1__0003_llmagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_llmagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_llmagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_llmagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_llmagent_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LLMAgent.from_config', {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1})


def test_behavior_positive_1__0004_llmagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_llmagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_llmagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_llmagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LLMAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LLMAgent'", 'occurrence': 1}, variant=2)
