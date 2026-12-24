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

MODULE_PATH = "src.common.http_client"
SOURCE_FILE = "src/common/http_client.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['HttpClient']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1}, {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_httpclient___new() -> None:
    assert_function_snapshot(SOURCE_FILE, 'HttpClient.__new__', {'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0001_httpclient___new() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_httpclient___new() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_httpclient___new() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_httpclient___new() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__new__', 'is_async': False, 'signature': '(cls, *args, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_httpclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'HttpClient.__init__', {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_httpclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_httpclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_httpclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_httpclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.__init__', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_httpclient_process_queued_requests() -> None:
    assert_function_snapshot(SOURCE_FILE, 'HttpClient.process_queued_requests', {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_httpclient_process_queued_requests() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_httpclient_process_queued_requests() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_httpclient_process_queued_requests() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_httpclient_process_queued_requests() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.process_queued_requests', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_httpclient_execute_no_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'HttpClient.execute_no_response', {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1})


def test_behavior_positive_1__0004_httpclient_execute_no_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_httpclient_execute_no_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_httpclient_execute_no_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_httpclient_execute_no_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_no_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_httpclient_execute_wait_response() -> None:
    assert_function_snapshot(SOURCE_FILE, 'HttpClient.execute_wait_response', {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1})


def test_behavior_positive_1__0005_httpclient_execute_wait_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_httpclient_execute_wait_response() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_httpclient_execute_wait_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_httpclient_execute_wait_response() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'HttpClient.execute_wait_response', 'is_async': False, 'signature': "(url, method = 'GET', params = None, data = None, json = None, headers = None, timeout = 5)", 'occurrence': 1}, variant=2)
