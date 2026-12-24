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

MODULE_PATH = "src.agent.cron.service"
SOURCE_FILE = "src/agent/cron/service.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['is_cron_execution_active', 'CronExecutionContext', '_now_ms', '_ensure_timezone', '_parse_cron_field', '_cron_weekday', '_matches_cron', '_next_cron_run_ms', 'CronService', 'CronServiceRegistry']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1}, {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1}, {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1}, {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1}, {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1}, {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1}, {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1}, {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1}, {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1}, {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1}, {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1}, {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1}, {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1}, {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1}, {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1}, {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1}, {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_is_cron_execution_active() -> None:
    assert_function_snapshot(SOURCE_FILE, 'is_cron_execution_active', {'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1})


def test_behavior_positive_1__0001_is_cron_execution_active() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_is_cron_execution_active() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_is_cron_execution_active() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_is_cron_execution_active() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'is_cron_execution_active', 'is_async': False, 'signature': '() -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_cronexecutioncontext___enter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronExecutionContext.__enter__', {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_cronexecutioncontext___enter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_cronexecutioncontext___enter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_cronexecutioncontext___enter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_cronexecutioncontext___enter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__enter__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_cronexecutioncontext___exit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronExecutionContext.__exit__', {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1})


def test_behavior_positive_1__0003_cronexecutioncontext___exit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_cronexecutioncontext___exit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_cronexecutioncontext___exit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_cronexecutioncontext___exit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronExecutionContext.__exit__', 'is_async': False, 'signature': '(self, exc_type, exc, tb)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_now_ms() -> None:
    assert_function_snapshot(SOURCE_FILE, '_now_ms', {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1})


def test_behavior_positive_1__0004_now_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_now_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_now_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_now_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_now_ms', 'is_async': False, 'signature': '() -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_ensure_timezone() -> None:
    assert_function_snapshot(SOURCE_FILE, '_ensure_timezone', {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1})


def test_behavior_positive_1__0005_ensure_timezone() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_ensure_timezone() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_ensure_timezone() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_ensure_timezone() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_ensure_timezone', 'is_async': False, 'signature': '(tz_name: str) -> ZoneInfo', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_parse_cron_field() -> None:
    assert_function_snapshot(SOURCE_FILE, '_parse_cron_field', {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1})


def test_behavior_positive_1__0006_parse_cron_field() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_parse_cron_field() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_parse_cron_field() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_parse_cron_field() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_parse_cron_field', 'is_async': False, 'signature': '(field: str, minimum: int, maximum: int) -> set[int] | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_cron_weekday() -> None:
    assert_function_snapshot(SOURCE_FILE, '_cron_weekday', {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1})


def test_behavior_positive_1__0007_cron_weekday() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_cron_weekday() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_cron_weekday() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_cron_weekday() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_cron_weekday', 'is_async': False, 'signature': '(dt: datetime) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_matches_cron() -> None:
    assert_function_snapshot(SOURCE_FILE, '_matches_cron', {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0008_matches_cron() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_matches_cron() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_matches_cron() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_matches_cron() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_matches_cron', 'is_async': False, 'signature': '(expr: str, current: datetime) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_next_cron_run_ms() -> None:
    assert_function_snapshot(SOURCE_FILE, '_next_cron_run_ms', {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1})


def test_behavior_positive_1__0009_next_cron_run_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_next_cron_run_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_next_cron_run_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_next_cron_run_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_next_cron_run_ms', 'is_async': False, 'signature': '(expr: str, tz_name: str, after_ms: int) -> int | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_cronservice___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.__init__', {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1})


def test_behavior_positive_1__0010_cronservice___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_cronservice___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_cronservice___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_cronservice___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.__init__', 'is_async': False, 'signature': "(self, *, user_id: str, storage_dir: Path, poll_interval_seconds: float = 1.0, default_timezone: str = 'Asia/Shanghai') -> None", 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_cronservice_start() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.start', {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0011_cronservice_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_cronservice_start() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_cronservice_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_cronservice_start() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.start', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_cronservice_stop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.stop', {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0012_cronservice_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_cronservice_stop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_cronservice_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_cronservice_stop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.stop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_cronservice__load_jobs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._load_jobs', {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0013_cronservice__load_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_cronservice__load_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_cronservice__load_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_cronservice__load_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._load_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_cronservice__persist_locked() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._persist_locked', {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0014_cronservice__persist_locked() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_cronservice__persist_locked() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_cronservice__persist_locked() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_cronservice__persist_locked() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._persist_locked', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_cronservice__compute_next_run_ms() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._compute_next_run_ms', {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1})


def test_behavior_positive_1__0015_cronservice__compute_next_run_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_cronservice__compute_next_run_ms() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_cronservice__compute_next_run_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_cronservice__compute_next_run_ms() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._compute_next_run_ms', 'is_async': False, 'signature': '(self, schedule: CronSchedule, after_ms: int) -> int | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_cronservice__should_remove_completed_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._should_remove_completed_job', {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0016_cronservice__should_remove_completed_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_cronservice__should_remove_completed_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_cronservice__should_remove_completed_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_cronservice__should_remove_completed_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._should_remove_completed_job', 'is_async': False, 'signature': '(job: CronJob) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_cronservice_add_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.add_job', {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1})


def test_behavior_positive_1__0017_cronservice_add_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_cronservice_add_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_cronservice_add_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_cronservice_add_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.add_job', 'is_async': False, 'signature': "(self, *, name: str, message: str, schedule: CronSchedule, deliver: bool = True, agent_name: str = 'root_agent', session_id: str = '', agent_args: dict[str, Any] | None = None, delete_after_run: bool = False) -> CronJob", 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_cronservice_list_jobs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.list_jobs', {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1})


def test_behavior_positive_1__0018_cronservice_list_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_cronservice_list_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_cronservice_list_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_cronservice_list_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.list_jobs', 'is_async': False, 'signature': '(self) -> list[CronJob]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_cronservice_get_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.get_job', {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1})


def test_behavior_positive_1__0019_cronservice_get_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_cronservice_get_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_cronservice_get_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_cronservice_get_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.get_job', 'is_async': False, 'signature': '(self, job_id: str) -> CronJob | None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_cronservice_remove_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService.remove_job', {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0020_cronservice_remove_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_cronservice_remove_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_cronservice_remove_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_cronservice_remove_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService.remove_job', 'is_async': False, 'signature': '(self, job_id: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_cronservice__run_loop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._run_loop', {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0021_cronservice__run_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_cronservice__run_loop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_cronservice__run_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_cronservice__run_loop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_loop', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_cronservice__dispatch_due_jobs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._dispatch_due_jobs', {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1})


def test_behavior_positive_1__0022_cronservice__dispatch_due_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_cronservice__dispatch_due_jobs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_cronservice__dispatch_due_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_cronservice__dispatch_due_jobs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._dispatch_due_jobs', 'is_async': False, 'signature': '(self) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_cronservice__execute_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._execute_job', {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1})


def test_behavior_positive_1__0023_cronservice__execute_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_cronservice__execute_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_cronservice__execute_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_cronservice__execute_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._execute_job', 'is_async': False, 'signature': '(self, job_id: str) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_cronservice__run_agent_job() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._run_agent_job', {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1})


def test_behavior_positive_1__0024_cronservice__run_agent_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_cronservice__run_agent_job() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_cronservice__run_agent_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_cronservice__run_agent_job() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._run_agent_job', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_cronservice__resolve_job_agent_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronService._resolve_job_agent_name', {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1})


def test_behavior_positive_1__0025_cronservice__resolve_job_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_cronservice__resolve_job_agent_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_cronservice__resolve_job_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_cronservice__resolve_job_agent_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronService._resolve_job_agent_name', 'is_async': False, 'signature': '(self, job: CronJob) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_cronserviceregistry__resolve_storage_dir() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronServiceRegistry._resolve_storage_dir', {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0026_cronserviceregistry__resolve_storage_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_cronserviceregistry__resolve_storage_dir() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_cronserviceregistry__resolve_storage_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_cronserviceregistry__resolve_storage_dir() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry._resolve_storage_dir', 'is_async': False, 'signature': '(cls, user_id: str) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_cronserviceregistry_get_service() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronServiceRegistry.get_service', {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1})


def test_behavior_positive_1__0027_cronserviceregistry_get_service() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_cronserviceregistry_get_service() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_cronserviceregistry_get_service() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_cronserviceregistry_get_service() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.get_service', 'is_async': False, 'signature': '(cls, user_id: str) -> CronService', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_cronserviceregistry_start_all() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronServiceRegistry.start_all', {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1})


def test_behavior_positive_1__0028_cronserviceregistry_start_all() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_cronserviceregistry_start_all() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_cronserviceregistry_start_all() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_cronserviceregistry_start_all() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.start_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_cronserviceregistry_stop_all() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronServiceRegistry.stop_all', {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1})


def test_behavior_positive_1__0029_cronserviceregistry_stop_all() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_cronserviceregistry_stop_all() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_cronserviceregistry_stop_all() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_cronserviceregistry_stop_all() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronServiceRegistry.stop_all', 'is_async': False, 'signature': '(cls) -> None', 'occurrence': 1}, variant=2)
