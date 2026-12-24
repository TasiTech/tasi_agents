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

MODULE_PATH = "src.agent.task_agent"
SOURCE_FILE = "src/agent/task_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['TaskAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_taskagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TaskAgent.__init__', {'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_taskagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_taskagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_taskagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_taskagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = DEFAULT_NAME, description: str = DEFAULT_DESCRIPTION, instruction: str = DEFAULT_INSTRUCTION, memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_taskagent__get_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TaskAgent._get_context', {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_taskagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_taskagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_taskagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_taskagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_taskagent_default_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'TaskAgent.default_config', {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_taskagent_default_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_taskagent_default_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_taskagent_default_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_taskagent_default_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'TaskAgent.default_config', 'is_async': False, 'signature': '(cls) -> Dict[str, Any]', 'occurrence': 1}, variant=2)
