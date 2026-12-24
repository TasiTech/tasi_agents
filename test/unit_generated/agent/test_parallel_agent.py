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

MODULE_PATH = "src.agent.parallel_agent"
SOURCE_FILE = "src/agent/parallel_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['ParallelAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1}, {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_parallelagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParallelAgent.__init__', {'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_parallelagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_parallelagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_parallelagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_parallelagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'ParallelAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_parallelagent_sub_agent_worker() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParallelAgent.sub_agent_worker', {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_parallelagent_sub_agent_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_parallelagent_sub_agent_worker() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_parallelagent_sub_agent_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_parallelagent_sub_agent_worker() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.sub_agent_worker', 'is_async': False, 'signature': '(self, sub_agent, query, history = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_parallelagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'ParallelAgent.generate', {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1})


def test_behavior_positive_1__0003_parallelagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_parallelagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_parallelagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_parallelagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'ParallelAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)
