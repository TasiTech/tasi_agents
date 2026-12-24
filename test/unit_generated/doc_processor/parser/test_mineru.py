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

MODULE_PATH = "src.doc_processor.parser.mineru"
SOURCE_FILE = "src/doc_processor/parser/mineru.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['MinerUParser']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1}, {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_mineruparser___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MinerUParser.__init__', {'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1})


def test_behavior_positive_1__0001_mineruparser___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_mineruparser___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_mineruparser___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_mineruparser___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.__init__', 'is_async': False, 'signature': '(self, file_path: str, output_dir, start_page: int = 0, end_page: int = 10000000000)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_mineruparser__covert_to_pdf() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MinerUParser._covert_to_pdf', {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_mineruparser__covert_to_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_mineruparser__covert_to_pdf() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_mineruparser__covert_to_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_mineruparser__covert_to_pdf() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser._covert_to_pdf', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_mineruparser_do_parse() -> None:
    assert_function_snapshot(SOURCE_FILE, 'MinerUParser.do_parse', {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_mineruparser_do_parse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_mineruparser_do_parse() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_mineruparser_do_parse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_mineruparser_do_parse() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'MinerUParser.do_parse', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)
