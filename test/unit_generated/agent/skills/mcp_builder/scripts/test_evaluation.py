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

MODULE_PATH = "src.agent.skills.mcp-builder.scripts.evaluation"
SOURCE_FILE = "src/agent/skills/mcp-builder/scripts/evaluation.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['parse_evaluation_file', 'extract_xml_content', 'agent_loop', 'evaluate_single_task', 'run_evaluation', 'parse_headers', 'parse_env_vars', 'main']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1}, {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1}, {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1}, {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1}, {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1}, {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1}, {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_parse_evaluation_file() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_evaluation_file', {'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0001_parse_evaluation_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_parse_evaluation_file() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_parse_evaluation_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_parse_evaluation_file() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_evaluation_file', 'is_async': False, 'signature': '(file_path: Path) -> list[dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_extract_xml_content() -> None:
    assert_function_snapshot(SOURCE_FILE, 'extract_xml_content', {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1})


def test_behavior_positive_1__0002_extract_xml_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_extract_xml_content() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_extract_xml_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_extract_xml_content() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'extract_xml_content', 'is_async': False, 'signature': '(text: str, tag: str) -> str | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_agent_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'agent_loop', {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0003_agent_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_agent_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_agent_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_agent_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'agent_loop', 'is_async': True, 'signature': '(client: Anthropic, model: str, question: str, tools: list[dict[str, Any]], connection: Any) -> tuple[str, dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_evaluate_single_task() -> None:
    assert_function_snapshot(SOURCE_FILE, 'evaluate_single_task', {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_evaluate_single_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_evaluate_single_task() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_evaluate_single_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_evaluate_single_task() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'evaluate_single_task', 'is_async': True, 'signature': '(client: Anthropic, model: str, qa_pair: dict[str, Any], tools: list[dict[str, Any]], connection: Any, task_index: int) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_run_evaluation() -> None:
    assert_function_snapshot(SOURCE_FILE, 'run_evaluation', {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1})


def test_behavior_positive_1__0005_run_evaluation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_run_evaluation() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_run_evaluation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_run_evaluation() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'run_evaluation', 'is_async': True, 'signature': "(eval_path: Path, connection: Any, model: str = 'claude-3-7-sonnet-20250219') -> str", 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_parse_headers() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_headers', {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0006_parse_headers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_parse_headers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_parse_headers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_parse_headers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_headers', 'is_async': False, 'signature': '(header_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_parse_env_vars() -> None:
    assert_function_snapshot(SOURCE_FILE, 'parse_env_vars', {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1})


def test_behavior_positive_1__0007_parse_env_vars() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_parse_env_vars() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_parse_env_vars() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_parse_env_vars() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'parse_env_vars', 'is_async': False, 'signature': '(env_list: list[str]) -> dict[str, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_main() -> None:
    assert_function_snapshot(SOURCE_FILE, 'main', {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_main() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_main() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'main', 'is_async': True, 'signature': '()', 'occurrence': 1}, variant=2)
