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

MODULE_PATH = "src.agent.loop_agent"
SOURCE_FILE = "src/agent/loop_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['LoopAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1}, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1}, {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1}, {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1}, {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1}, {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1}, {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1}, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_loopagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.__init__', {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0001_loopagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_loopagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_loopagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_loopagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'LoopAgent', description: str = '', instruction: str = '', memory: bool = False, tools: Optional[List[BaseTool]] = None, sub_agents: Optional[List[Agent]] = None, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_loopagent__call_llm() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._call_llm', {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0002_loopagent__call_llm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_loopagent__call_llm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_loopagent__call_llm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_loopagent__call_llm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, with_tools: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_loopagent__root_reasoning_llm_kwargs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._root_reasoning_llm_kwargs', {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1})


def test_behavior_positive_1__0003_loopagent__root_reasoning_llm_kwargs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_loopagent__root_reasoning_llm_kwargs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_loopagent__root_reasoning_llm_kwargs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_loopagent__root_reasoning_llm_kwargs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._root_reasoning_llm_kwargs', 'is_async': False, 'signature': '(self) -> Dict[str, bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_loopagent__strip_think_blocks() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._strip_think_blocks', {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_loopagent__strip_think_blocks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_loopagent__strip_think_blocks() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_loopagent__strip_think_blocks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_loopagent__strip_think_blocks() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._strip_think_blocks', 'is_async': False, 'signature': '(text: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_loopagent__coerce_plain_tool_call() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._coerce_plain_tool_call', {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0005_loopagent__coerce_plain_tool_call() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_loopagent__coerce_plain_tool_call() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_loopagent__coerce_plain_tool_call() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_loopagent__coerce_plain_tool_call() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._coerce_plain_tool_call', 'is_async': False, 'signature': '(self, content: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_loopagent__normalize_tool_config_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._normalize_tool_config_names', {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1})


def test_behavior_positive_1__0006_loopagent__normalize_tool_config_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_loopagent__normalize_tool_config_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_loopagent__normalize_tool_config_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_loopagent__normalize_tool_config_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._normalize_tool_config_names', 'is_async': False, 'signature': '(tool_configs: Any) -> Optional[List[str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_loopagent__find_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._find_tool', {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1})


def test_behavior_positive_1__0007_loopagent__find_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_loopagent__find_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_loopagent__find_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_loopagent__find_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._find_tool', 'is_async': False, 'signature': '(self, tool_name: str) -> Optional[BaseTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_loopagent__execute_tool() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._execute_tool', {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0008_loopagent__execute_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_loopagent__execute_tool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_loopagent__execute_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_loopagent__execute_tool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._execute_tool', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any]) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_loopagent__should_emit_tool_intermediate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._should_emit_tool_intermediate', {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0009_loopagent__should_emit_tool_intermediate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_loopagent__should_emit_tool_intermediate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_loopagent__should_emit_tool_intermediate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_loopagent__should_emit_tool_intermediate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._should_emit_tool_intermediate', 'is_async': False, 'signature': '(self, tool_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_loopagent__format_tool_call_trace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._format_tool_call_trace', {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0010_loopagent__format_tool_call_trace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_loopagent__format_tool_call_trace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_loopagent__format_tool_call_trace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_loopagent__format_tool_call_trace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_call_trace', 'is_async': False, 'signature': '(self, tool_name: str, tool_call: Dict[str, Any]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_loopagent__format_tool_result_trace() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._format_tool_result_trace', {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1})


def test_behavior_positive_1__0011_loopagent__format_tool_result_trace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_loopagent__format_tool_result_trace() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_loopagent__format_tool_result_trace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_loopagent__format_tool_result_trace() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._format_tool_result_trace', 'is_async': False, 'signature': '(self, tool_result: ToolResult) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_loopagent__add_tool_result() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._add_tool_result', {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0012_loopagent__add_tool_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_loopagent__add_tool_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_loopagent__add_tool_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_loopagent__add_tool_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_tool_result', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], tool_call_id: str, tool_name: str, result: str) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_loopagent__add_assistant_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._add_assistant_message', {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0013_loopagent__add_assistant_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_loopagent__add_assistant_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_loopagent__add_assistant_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_loopagent__add_assistant_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._add_assistant_message', 'is_async': False, 'signature': '(self, messages: list[dict[str, Any]], content: str | None, tool_calls: list[dict[str, Any]] | None = None, reasoning_content: str | None = None) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_loopagent__persist_session_tool_calls() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._persist_session_tool_calls', {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1})


def test_behavior_positive_1__0014_loopagent__persist_session_tool_calls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_loopagent__persist_session_tool_calls() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_loopagent__persist_session_tool_calls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_loopagent__persist_session_tool_calls() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_calls', 'is_async': False, 'signature': "(self, content: str, tool_calls: List[Dict[str, Any]], *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_loopagent__persist_session_tool_result() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._persist_session_tool_result', {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1})


def test_behavior_positive_1__0015_loopagent__persist_session_tool_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_loopagent__persist_session_tool_result() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_loopagent__persist_session_tool_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_loopagent__persist_session_tool_result() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._persist_session_tool_result', 'is_async': False, 'signature': '(self, tool_call: Dict[str, Any], tool_name: str, tool_result: ToolResult) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_loopagent__extract_json_object() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._extract_json_object', {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0016_loopagent__extract_json_object() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_loopagent__extract_json_object() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_loopagent__extract_json_object() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_loopagent__extract_json_object() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._extract_json_object', 'is_async': False, 'signature': '(cls, text: str) -> Optional[Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_loopagent__infer_termination_status() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._infer_termination_status', {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0017_loopagent__infer_termination_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_loopagent__infer_termination_status() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_loopagent__infer_termination_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_loopagent__infer_termination_status() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._infer_termination_status', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_loopagent__parse_yes_no_decision() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._parse_yes_no_decision', {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0018_loopagent__parse_yes_no_decision() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_loopagent__parse_yes_no_decision() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_loopagent__parse_yes_no_decision() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_loopagent__parse_yes_no_decision() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._parse_yes_no_decision', 'is_async': False, 'signature': '(cls, decision_text: str, latest_assistant_content: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_loopagent__get_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent._get_context', {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0019_loopagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_loopagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_loopagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_loopagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_loopagent_decide_termination() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.decide_termination', {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0020_loopagent_decide_termination() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_loopagent_decide_termination() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_loopagent_decide_termination() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_loopagent_decide_termination() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.decide_termination', 'is_async': False, 'signature': '(self, query, history_messages) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_loopagent_make_summary() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.make_summary', {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1})


def test_behavior_positive_1__0021_loopagent_make_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_loopagent_make_summary() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_loopagent_make_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_loopagent_make_summary() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.make_summary', 'is_async': False, 'signature': '(self, query, system_instruction, history_messages = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_loopagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.generate', {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1})


def test_behavior_positive_1__0022_loopagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_loopagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_loopagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_loopagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.generate', 'is_async': False, 'signature': '(self, query, history = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_loopagent_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'LoopAgent.from_config', {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1})


def test_behavior_positive_1__0023_loopagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_loopagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_loopagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_loopagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'LoopAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'LoopAgent'", 'occurrence': 1}, variant=2)
