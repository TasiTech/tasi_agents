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

MODULE_PATH = "src.agent.tools.cron_tool"
SOURCE_FILE = "src/agent/tools/cron_tool.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['CronTool']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1}, {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1}, {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1}, {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1}, {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1}, {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_crontool___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool.__init__', {'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0001_crontool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_crontool___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_crontool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_crontool___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.__init__', 'is_async': False, 'signature': '(self, user_id: str | None = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_crontool_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool.name', {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0002_crontool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_crontool_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_crontool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_crontool_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.name', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_crontool_description() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool.description', {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1})


def test_behavior_positive_1__0003_crontool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_crontool_description() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_crontool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_crontool_description() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.description', 'is_async': False, 'signature': '(self) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_crontool_parameters() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool.parameters', {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0004_crontool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_crontool_parameters() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_crontool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_crontool_parameters() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.parameters', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_crontool_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool.execute', {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1})


def test_behavior_positive_1__0005_crontool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_crontool_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_crontool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_crontool_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool.execute', 'is_async': True, 'signature': "(self, action: str, name: str | None = None, message: str = '', every_seconds: int | None = None, cron_expr: str | None = None, tz: str | None = None, at: str | None = None, job_id: str | None = None, deliver: bool = True, agent_name: str | None = None, session_id: str | None = None, user_id: str | None = None, agent_args: dict[str, Any] | None = None, **kwargs: Any) -> ToolResult", 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_crontool__resolve_target_agent_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._resolve_target_agent_name', {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0006_crontool__resolve_target_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_crontool__resolve_target_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_crontool__resolve_target_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_crontool__resolve_target_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._resolve_target_agent_name', 'is_async': False, 'signature': '(self, agent_name: str | None, caller_agent_name: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_crontool__validate_timezone() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._validate_timezone', {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0007_crontool__validate_timezone() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_crontool__validate_timezone() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_crontool__validate_timezone() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_crontool__validate_timezone() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._validate_timezone', 'is_async': False, 'signature': '(tz_name: str | None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_crontool__add_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._add_job', {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1})


def test_behavior_positive_1__0008_crontool__add_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_crontool__add_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_crontool__add_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_crontool__add_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._add_job', 'is_async': False, 'signature': '(self, *, service, name: str | None, message: str, every_seconds: int | None, cron_expr: str | None, tz: str | None, at: str | None, deliver: bool, agent_name: str, session_id: str, agent_args: dict[str, Any])', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_crontool__format_timestamp() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._format_timestamp', {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0009_crontool__format_timestamp() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_crontool__format_timestamp() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_crontool__format_timestamp() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_crontool__format_timestamp() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timestamp', 'is_async': False, 'signature': '(ms: int | None, tz_name: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_crontool__format_timing() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._format_timing', {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0010_crontool__format_timing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_crontool__format_timing() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_crontool__format_timing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_crontool__format_timing() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._format_timing', 'is_async': False, 'signature': '(self, schedule: CronSchedule, default_timezone: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_crontool__list_jobs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronTool._list_jobs', {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1})


def test_behavior_positive_1__0011_crontool__list_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_crontool__list_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_crontool__list_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_crontool__list_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronTool._list_jobs', 'is_async': False, 'signature': '(self, service) -> str', 'occurrence': 1}, variant=2)
