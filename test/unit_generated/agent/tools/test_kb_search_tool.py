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

MODULE_PATH = "src.agent.tools.kb_search_tool"
SOURCE_FILE = "src/agent/tools/kb_search_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['KBSearchTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_kbsearchtool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KBSearchTool.name', {'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_kbsearchtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_kbsearchtool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_kbsearchtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_kbsearchtool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_kbsearchtool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KBSearchTool.description', {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_kbsearchtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_kbsearchtool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_kbsearchtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_kbsearchtool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_kbsearchtool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KBSearchTool.parameters', {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_kbsearchtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_kbsearchtool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_kbsearchtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_kbsearchtool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_kbsearchtool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'KBSearchTool.execute', {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1})


def test_behavior_positive_1__0004_kbsearchtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_kbsearchtool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_kbsearchtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_kbsearchtool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'KBSearchTool.execute', 'is_async': True, 'signature': "(self, query: str, top_k: int = 3, user_id: str = 'default_user', kb_id: str = 'default_kb', doc_ids: Optional[List[str]] = None, retrieval_type = 'rt_vector', retrieval_threshold = 0.1) -> ToolResult", 'occurrence': 1}, variant=2)
