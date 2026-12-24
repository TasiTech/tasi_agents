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

MODULE_PATH = "src.agent.tools.skill_tool"
SOURCE_FILE = "src/agent/tools/skill_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['SkillTool', 'strip_emojis', 'normalize_tool_name', 'sanitize_metadata']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1}, {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1}, {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1}, {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1}, {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1}, {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_skilltool_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.type', {'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0001_skilltool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_skilltool_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_skilltool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_skilltool_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.type', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_skilltool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.__init__', {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1})


def test_behavior_positive_1__0002_skilltool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_skilltool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_skilltool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_skilltool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.__init__', 'is_async': False, 'signature': "(self, name: str, description: str, parameters: Dict[str, Any], execution: Dict[str, Any], content: str, allowed_tools: List[str], metadata: Optional[Dict[str, Any]] = None, skill_dir: str = '') -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_skilltool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.name', {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_skilltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_skilltool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_skilltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_skilltool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_skilltool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.description', {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0004_skilltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_skilltool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_skilltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_skilltool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_skilltool_display_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.display_name', {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_skilltool_display_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_skilltool_display_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_skilltool_display_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_skilltool_display_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.display_name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_skilltool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.parameters', {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0006_skilltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_skilltool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_skilltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_skilltool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.parameters', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_skilltool_content() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.content', {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0007_skilltool_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_skilltool_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_skilltool_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_skilltool_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.content', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_skilltool_allowed_tools() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.allowed_tools', {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0008_skilltool_allowed_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_skilltool_allowed_tools() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_skilltool_allowed_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_skilltool_allowed_tools() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.allowed_tools', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_skilltool_metadata() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.metadata', {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0009_skilltool_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_skilltool_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_skilltool_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_skilltool_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.metadata', 'is_async': False, 'signature': '(self) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_skilltool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.execute', {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1})


def test_behavior_positive_1__0010_skilltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_skilltool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_skilltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_skilltool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.execute', 'is_async': True, 'signature': '(self, **kwargs) -> ToolResult', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_skilltool_from_directory() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool.from_directory', {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1})


def test_behavior_positive_1__0011_skilltool_from_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_skilltool_from_directory() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_skilltool_from_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_skilltool_from_directory() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool.from_directory', 'is_async': False, 'signature': "(cls, skill_path: str | Path) -> 'SkillTool'", 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_skilltool__process_skill_paths() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillTool._process_skill_paths', {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1})


def test_behavior_positive_1__0012_skilltool__process_skill_paths() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_skilltool__process_skill_paths() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_skilltool__process_skill_paths() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_skilltool__process_skill_paths() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillTool._process_skill_paths', 'is_async': False, 'signature': '(self, content: str, skill_dir: Path) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_strip_emojis() -> None:
    assert_function_snapshot(SOURCE_FILE, 'strip_emojis', {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_strip_emojis() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_strip_emojis() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_strip_emojis() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_strip_emojis() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'strip_emojis', 'is_async': False, 'signature': '(text: Optional[str]) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_normalize_tool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'normalize_tool_name', {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1})


def test_behavior_positive_1__0014_normalize_tool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_normalize_tool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_normalize_tool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_normalize_tool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'normalize_tool_name', 'is_async': False, 'signature': '(name: Optional[str], skill_dir: Optional[Path] = None) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_sanitize_metadata() -> None:
    assert_function_snapshot(SOURCE_FILE, 'sanitize_metadata', {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0015_sanitize_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_sanitize_metadata() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_sanitize_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_sanitize_metadata() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'sanitize_metadata', 'is_async': False, 'signature': '(obj: Any) -> Any', 'occurrence': 1}, variant=2)
