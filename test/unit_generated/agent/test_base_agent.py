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

MODULE_PATH = "src.agent.base_agent"
SOURCE_FILE = "src/agent/base_agent.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['get_memory_instance', '_log_safe_preview', '_coerce_optional_bool', '_coerce_int_range', '_coerce_optional_float_range', 'agent_runtime_args_from_config', 'resolve_model_configs_for_agent', 'resolve_default_model_name', 'normalize_response_language', 'response_language_instruction', 'delegated_agent_args', 'BaseAgent']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1}, {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1}, {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1}, {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1}, {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1}, {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1}, {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1}, {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2}, {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1}, {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1}, {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1}, {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1}, {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1}, {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1}, {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1}, {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1}, {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1}, {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_get_memory_instance() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_memory_instance', {'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1})


def test_behavior_positive_1__0001_get_memory_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_get_memory_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_get_memory_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_get_memory_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_memory_instance', 'is_async': False, 'signature': "(user_id: str = 'default_user')", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_log_safe_preview() -> None:
    assert_function_snapshot(SOURCE_FILE, '_log_safe_preview', {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_log_safe_preview() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_log_safe_preview() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_log_safe_preview() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_log_safe_preview() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_log_safe_preview', 'is_async': False, 'signature': '(value: Any, limit: int = 200) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_coerce_optional_bool() -> None:
    assert_function_snapshot(SOURCE_FILE, '_coerce_optional_bool', {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1})


def test_behavior_positive_1__0003_coerce_optional_bool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_coerce_optional_bool() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_coerce_optional_bool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_coerce_optional_bool() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_bool', 'is_async': False, 'signature': '(value: Any) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_coerce_int_range() -> None:
    assert_function_snapshot(SOURCE_FILE, '_coerce_int_range', {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1})


def test_behavior_positive_1__0004_coerce_int_range() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_coerce_int_range() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_coerce_int_range() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_coerce_int_range() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_int_range', 'is_async': False, 'signature': '(value: Any, default: int, *, min_value: int, max_value: int) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_coerce_optional_float_range() -> None:
    assert_function_snapshot(SOURCE_FILE, '_coerce_optional_float_range', {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1})


def test_behavior_positive_1__0005_coerce_optional_float_range() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_coerce_optional_float_range() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_coerce_optional_float_range() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_coerce_optional_float_range() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_coerce_optional_float_range', 'is_async': False, 'signature': '(value: Any, default: Optional[float] = None, *, min_value: float, max_value: float) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_agent_runtime_args_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'agent_runtime_args_from_config', {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_agent_runtime_args_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_agent_runtime_args_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_agent_runtime_args_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_agent_runtime_args_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_runtime_args_from_config', 'is_async': False, 'signature': '(config: Dict[str, Any], args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_resolve_model_configs_for_agent() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_model_configs_for_agent', {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0007_resolve_model_configs_for_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_resolve_model_configs_for_agent() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_resolve_model_configs_for_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_resolve_model_configs_for_agent() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_model_configs_for_agent', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, agent_class: Optional[str] = None) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_resolve_default_model_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'resolve_default_model_name', {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0008_resolve_default_model_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_resolve_default_model_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_resolve_default_model_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_resolve_default_model_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'resolve_default_model_name', 'is_async': False, 'signature': '(agent_name: Optional[str] = None, model_configs: Optional[Dict[str, Any]] = None, agent_class: Optional[str] = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_normalize_response_language() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_response_language', {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1})


def test_behavior_positive_1__0009_normalize_response_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_normalize_response_language() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_normalize_response_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_normalize_response_language() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_response_language', 'is_async': False, 'signature': '(language: Optional[str]) -> Optional[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_response_language_instruction() -> None:
    assert_function_snapshot(SOURCE_FILE, 'response_language_instruction', {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0010_response_language_instruction() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_response_language_instruction() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_response_language_instruction() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_response_language_instruction() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'response_language_instruction', 'is_async': False, 'signature': '(language: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_delegated_agent_args() -> None:
    assert_function_snapshot(SOURCE_FILE, 'delegated_agent_args', {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0011_delegated_agent_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_delegated_agent_args() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_delegated_agent_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_delegated_agent_args() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'delegated_agent_args', 'is_async': False, 'signature': '(args: Optional[Dict[str, Any]], *extra_excluded_keys: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_baseagent___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.__init__', {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1})


def test_behavior_positive_1__0012_baseagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_baseagent___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_baseagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_baseagent___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.__init__', 'is_async': False, 'signature': "(self, user_id: str = 'default_user', session_id: str = 'default_session', name: str = 'BaseAgent', description: str = '', instruction: str = '', memory: bool = False, args: Optional[Dict[str, Any]] = None)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_baseagent_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.description', {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_baseagent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_baseagent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_baseagent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_baseagent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_baseagent_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.description', {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2})


def test_behavior_positive_1__0014_baseagent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2}, variant=1)


def test_behavior_positive_2__0014_baseagent_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2}, variant=2)


def test_behavior_negative_1__0014_baseagent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2}, variant=1)


def test_behavior_negative_2__0014_baseagent_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.description', 'is_async': False, 'signature': '(self, value: str)', 'occurrence': 2}, variant=2)


def test_function_snapshot__0015_baseagent__call_llm() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._call_llm', {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0015_baseagent__call_llm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_baseagent__call_llm() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_baseagent__call_llm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_baseagent__call_llm() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._call_llm', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]], stream: bool = True, response_format: Optional[Dict[str, Any]] = None, **kwargs: Any) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_baseagent__resolve_reasoning_enabled() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._resolve_reasoning_enabled', {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1})


def test_behavior_positive_1__0016_baseagent__resolve_reasoning_enabled() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_baseagent__resolve_reasoning_enabled() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_baseagent__resolve_reasoning_enabled() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_baseagent__resolve_reasoning_enabled() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._resolve_reasoning_enabled', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Optional[bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_baseagent__reasoning_llm_kwargs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._reasoning_llm_kwargs', {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1})


def test_behavior_positive_1__0017_baseagent__reasoning_llm_kwargs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_baseagent__reasoning_llm_kwargs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_baseagent__reasoning_llm_kwargs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_baseagent__reasoning_llm_kwargs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._reasoning_llm_kwargs', 'is_async': False, 'signature': '(self, default: Optional[bool] = None) -> Dict[str, bool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_baseagent__history_record_to_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._history_record_to_message', {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1})


def test_behavior_positive_1__0018_baseagent__history_record_to_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_baseagent__history_record_to_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_baseagent__history_record_to_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_baseagent__history_record_to_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._history_record_to_message', 'is_async': False, 'signature': '(self, record: Dict[str, Any]) -> Optional[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_baseagent__build_messages() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._build_messages', {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1})


def test_behavior_positive_1__0019_baseagent__build_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_baseagent__build_messages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_baseagent__build_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_baseagent__build_messages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._build_messages', 'is_async': False, 'signature': '(self, query: str, system_instruction: str, history: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_baseagent__persist_session_system_prompt() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._persist_session_system_prompt', {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0020_baseagent__persist_session_system_prompt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_baseagent__persist_session_system_prompt() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_baseagent__persist_session_system_prompt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_baseagent__persist_session_system_prompt() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_system_prompt', 'is_async': False, 'signature': '(self, prompt: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_baseagent__persist_session_usage() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._persist_session_usage', {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1})


def test_behavior_positive_1__0021_baseagent__persist_session_usage() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_baseagent__persist_session_usage() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_baseagent__persist_session_usage() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_baseagent__persist_session_usage() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_usage', 'is_async': False, 'signature': '(self, usage: Optional[Dict[str, Any]]) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_baseagent__persist_session_event() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._persist_session_event', {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1})


def test_behavior_positive_1__0022_baseagent__persist_session_event() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_baseagent__persist_session_event() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_baseagent__persist_session_event() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_baseagent__persist_session_event() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_event', 'is_async': False, 'signature': "(self, event_type: str, content: Any = '', *, chunk_type: str = '', data_type: str = '', extra: Optional[Dict[str, Any]] = None) -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_baseagent__persist_session_assistant_message() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._persist_session_assistant_message', {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1})


def test_behavior_positive_1__0023_baseagent__persist_session_assistant_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_baseagent__persist_session_assistant_message() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_baseagent__persist_session_assistant_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_baseagent__persist_session_assistant_message() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._persist_session_assistant_message', 'is_async': False, 'signature': "(self, content: str, *, reasoning_content: str = '') -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_baseagent__get_context() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._get_context', {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0024_baseagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_baseagent__get_context() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_baseagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_baseagent__get_context() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._get_context', 'is_async': False, 'signature': '(self, query, use_emotion = False, language = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_baseagent__save_to_memory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._save_to_memory', {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1})


def test_behavior_positive_1__0025_baseagent__save_to_memory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_baseagent__save_to_memory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_baseagent__save_to_memory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_baseagent__save_to_memory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._save_to_memory', 'is_async': False, 'signature': '(self, messages: List[Dict[str, Any]])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_baseagent__extract_emotion_from_stream() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent._extract_emotion_from_stream', {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0026_baseagent__extract_emotion_from_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_baseagent__extract_emotion_from_stream() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_baseagent__extract_emotion_from_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_baseagent__extract_emotion_from_stream() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent._extract_emotion_from_stream', 'is_async': False, 'signature': '(self, content: str, emotion_value: Optional[str], pending_text: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_baseagent_generate() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.generate', {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1})


def test_behavior_positive_1__0027_baseagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_baseagent_generate() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_baseagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_baseagent_generate() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.generate', 'is_async': False, 'signature': '(self, query: str, history: Optional[List[Dict[str, Any]]] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_baseagent_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.close', {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0028_baseagent_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_baseagent_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_baseagent_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_baseagent_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.close', 'is_async': True, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_baseagent_from_config() -> None:
    assert_function_snapshot(SOURCE_FILE, 'BaseAgent.from_config', {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1})


def test_behavior_positive_1__0029_baseagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_baseagent_from_config() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_baseagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_baseagent_from_config() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'BaseAgent.from_config', 'is_async': False, 'signature': "(cls, config: Union[Dict[str, Any], str] = None, user_id: str = 'default_user', session_id: str = 'default_session', args: Optional[Dict[str, Any]] = None) -> 'BaseAgent'", 'occurrence': 1}, variant=2)
