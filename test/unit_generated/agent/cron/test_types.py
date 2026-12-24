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

MODULE_PATH = "src.agent.cron.types"
SOURCE_FILE = "src/agent/cron/types.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['CronSchedule', 'CronJobState', 'CronJob']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1}, {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1}, {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_cronschedule_to_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronSchedule.to_dict', {'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0001_cronschedule_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_cronschedule_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_cronschedule_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_cronschedule_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_cronschedule_from_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronSchedule.from_dict', {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1})


def test_behavior_positive_1__0002_cronschedule_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_cronschedule_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_cronschedule_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_cronschedule_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronSchedule.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronSchedule'", 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_cronjobstate_to_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronJobState.to_dict', {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0003_cronjobstate_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_cronjobstate_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_cronjobstate_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_cronjobstate_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_cronjobstate_from_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronJobState.from_dict', {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1})


def test_behavior_positive_1__0004_cronjobstate_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_cronjobstate_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_cronjobstate_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_cronjobstate_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJobState.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any] | None) -> 'CronJobState'", 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_cronjob_to_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronJob.to_dict', {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0005_cronjob_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_cronjob_to_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_cronjob_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_cronjob_to_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.to_dict', 'is_async': False, 'signature': '(self) -> dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_cronjob_from_dict() -> None:
    assert_function_snapshot(SOURCE_FILE, 'CronJob.from_dict', {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1})


def test_behavior_positive_1__0006_cronjob_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_cronjob_from_dict() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_cronjob_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_cronjob_from_dict() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'CronJob.from_dict', 'is_async': False, 'signature': "(cls, data: dict[str, Any]) -> 'CronJob'", 'occurrence': 1}, variant=2)
