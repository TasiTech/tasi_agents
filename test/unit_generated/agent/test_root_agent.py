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

MODULE_PATH = "src.agent.root_agent"
SOURCE_FILE = "src/agent/root_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['LoopAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_rootagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.__init__', {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_rootagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_rootagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_rootagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_rootagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List['BaseAgent']] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_rootagent__strip_think_blocks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._strip_think_blocks', {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_rootagent__strip_think_blocks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_rootagent__strip_think_blocks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_rootagent__strip_think_blocks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_rootagent__strip_think_blocks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_rootagent__extract_json_object() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._extract_json_object', {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0003_rootagent__extract_json_object() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_rootagent__extract_json_object() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_rootagent__extract_json_object() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_rootagent__extract_json_object() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_rootagent__infer_termination_status() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._infer_termination_status', {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_rootagent__infer_termination_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_rootagent__infer_termination_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_rootagent__infer_termination_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_rootagent__infer_termination_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_rootagent__parse_yes_no_decision() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._parse_yes_no_decision', {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0005_rootagent__parse_yes_no_decision() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_rootagent__parse_yes_no_decision() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_rootagent__parse_yes_no_decision() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_rootagent__parse_yes_no_decision() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_rootagent__get_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._get_context', {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_rootagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_rootagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_rootagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_rootagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_rootagent_decide_termination() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.decide_termination', {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0007_rootagent_decide_termination() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_rootagent_decide_termination() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_rootagent_decide_termination() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_rootagent_decide_termination() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_rootagent_make_summary() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.make_summary', {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1})


def test_behavior_positive_1__0008_rootagent_make_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_rootagent_make_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_rootagent_make_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_rootagent_make_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_rootagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.generate', {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1})


def test_behavior_positive_1__0009_rootagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_rootagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_rootagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_rootagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_rootagent_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.from_config', {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1})


def test_behavior_positive_1__0010_rootagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_rootagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_rootagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_rootagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=2)
