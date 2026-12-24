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

MODULE_PATH = "src.common.data_base"
SOURCE_FILE = "src/common/data_base.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['SQLiteClient', 'RedisClient', '_get_database_client_singleton_lock', '_create_database_client', 'get_database_client']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1}, {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1}, {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1}, {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1}, {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1}, {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1}, {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1}, {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1}, {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1}, {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1}, {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1}, {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1}, {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1}, {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1}, {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1}, {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1}, {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1}, {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1}, {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_sqliteclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.__init__', {'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1})


def test_behavior_positive_1__0001_sqliteclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_sqliteclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_sqliteclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_sqliteclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.__init__', 'is_async': False, 'signature': "(self, db_path: str = 'local_db.sqlite', **kwargs)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_sqliteclient__get_conn() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._get_conn', {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0002_sqliteclient__get_conn() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_sqliteclient__get_conn() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_sqliteclient__get_conn() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_sqliteclient__get_conn() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_conn', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_sqliteclient__init_db() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._init_db', {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0003_sqliteclient__init_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_sqliteclient__init_db() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_sqliteclient__init_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_sqliteclient__init_db() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._init_db', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_sqliteclient_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.close', {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0004_sqliteclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_sqliteclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_sqliteclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_sqliteclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_sqliteclient__check_expiry() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._check_expiry', {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0005_sqliteclient__check_expiry() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_sqliteclient__check_expiry() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_sqliteclient__check_expiry() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_sqliteclient__check_expiry() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._check_expiry', 'is_async': False, 'signature': '(self, key: str, cursor) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_sqliteclient__set_raw() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._set_raw', {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0006_sqliteclient__set_raw() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_sqliteclient__set_raw() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_sqliteclient__set_raw() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_sqliteclient__set_raw() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._set_raw', 'is_async': False, 'signature': '(self, cursor, key, value, type_str, ex = None, px = None, nx = False, xx = False) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_sqliteclient__get_raw() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._get_raw', {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1})


def test_behavior_positive_1__0007_sqliteclient__get_raw() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_sqliteclient__get_raw() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_sqliteclient__get_raw() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_sqliteclient__get_raw() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._get_raw', 'is_async': False, 'signature': '(self, cursor, key) -> Tuple[Any, str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_sqliteclient_exists() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.exists', {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0008_sqliteclient_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_sqliteclient_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_sqliteclient_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_sqliteclient_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_sqliteclient_delete() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.delete', {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0009_sqliteclient_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_sqliteclient_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_sqliteclient_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_sqliteclient_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_sqliteclient_expire() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.expire', {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0010_sqliteclient_expire() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_sqliteclient_expire() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_sqliteclient_expire() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_sqliteclient_expire() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_sqliteclient_expire_at() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.expire_at', {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0011_sqliteclient_expire_at() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_sqliteclient_expire_at() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_sqliteclient_expire_at() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_sqliteclient_expire_at() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_sqliteclient_ttl() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.ttl', {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0012_sqliteclient_ttl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_sqliteclient_ttl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_sqliteclient_ttl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_sqliteclient_ttl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_sqliteclient_keys() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.keys', {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0013_sqliteclient_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_sqliteclient_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_sqliteclient_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_sqliteclient_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_sqliteclient_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.type', {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0014_sqliteclient_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_sqliteclient_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_sqliteclient_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_sqliteclient_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_sqliteclient_rename() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.rename', {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0015_sqliteclient_rename() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_sqliteclient_rename() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_sqliteclient_rename() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_sqliteclient_rename() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_sqliteclient_set() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.set', {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0016_sqliteclient_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_sqliteclient_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_sqliteclient_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_sqliteclient_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_sqliteclient_get() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.get', {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0017_sqliteclient_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_sqliteclient_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_sqliteclient_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_sqliteclient_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_sqliteclient_setex() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.setex', {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0018_sqliteclient_setex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_sqliteclient_setex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_sqliteclient_setex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_sqliteclient_setex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_sqliteclient_setnx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.setnx', {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0019_sqliteclient_setnx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_sqliteclient_setnx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_sqliteclient_setnx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_sqliteclient_setnx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_sqliteclient_incr() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.incr', {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0020_sqliteclient_incr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_sqliteclient_incr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_sqliteclient_incr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_sqliteclient_incr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_sqliteclient_decr() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.decr', {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0021_sqliteclient_decr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_sqliteclient_decr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_sqliteclient_decr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_sqliteclient_decr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_sqliteclient_mset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.mset', {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0022_sqliteclient_mset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_sqliteclient_mset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_sqliteclient_mset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_sqliteclient_mset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_sqliteclient_mget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.mget', {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0023_sqliteclient_mget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_sqliteclient_mget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_sqliteclient_mget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_sqliteclient_mget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_sqliteclient__h_op() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._h_op', {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1})


def test_behavior_positive_1__0024_sqliteclient__h_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_sqliteclient__h_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_sqliteclient__h_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_sqliteclient__h_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._h_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_sqliteclient_hset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hset', {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0025_sqliteclient_hset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_sqliteclient_hset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_sqliteclient_hset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_sqliteclient_hset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_sqliteclient_hget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hget', {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0026_sqliteclient_hget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_sqliteclient_hget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_sqliteclient_hget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_sqliteclient_hget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_sqliteclient_hmset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hmset', {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0027_sqliteclient_hmset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_sqliteclient_hmset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_sqliteclient_hmset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_sqliteclient_hmset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_sqliteclient_hmget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hmget', {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0028_sqliteclient_hmget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_sqliteclient_hmget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_sqliteclient_hmget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_sqliteclient_hmget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_sqliteclient_hgetall() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hgetall', {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0029_sqliteclient_hgetall() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_sqliteclient_hgetall() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_sqliteclient_hgetall() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_sqliteclient_hgetall() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0030_sqliteclient_hdel() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hdel', {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0030_sqliteclient_hdel() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0030_sqliteclient_hdel() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0030_sqliteclient_hdel() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0030_sqliteclient_hdel() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0031_sqliteclient_hexists() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hexists', {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0031_sqliteclient_hexists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0031_sqliteclient_hexists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0031_sqliteclient_hexists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0031_sqliteclient_hexists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0032_sqliteclient_hkeys() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hkeys', {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0032_sqliteclient_hkeys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0032_sqliteclient_hkeys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0032_sqliteclient_hkeys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0032_sqliteclient_hkeys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0033_sqliteclient_hvals() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hvals', {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0033_sqliteclient_hvals() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0033_sqliteclient_hvals() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0033_sqliteclient_hvals() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0033_sqliteclient_hvals() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0034_sqliteclient_hlen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hlen', {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0034_sqliteclient_hlen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0034_sqliteclient_hlen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0034_sqliteclient_hlen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0034_sqliteclient_hlen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0035_sqliteclient_hincrby() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.hincrby', {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0035_sqliteclient_hincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0035_sqliteclient_hincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0035_sqliteclient_hincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0035_sqliteclient_hincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0036_sqliteclient__l_op() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._l_op', {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1})


def test_behavior_positive_1__0036_sqliteclient__l_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0036_sqliteclient__l_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0036_sqliteclient__l_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0036_sqliteclient__l_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._l_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0037_sqliteclient_lpush() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lpush', {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0037_sqliteclient_lpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0037_sqliteclient_lpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0037_sqliteclient_lpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0037_sqliteclient_lpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0038_sqliteclient_rpush() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.rpush', {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0038_sqliteclient_rpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0038_sqliteclient_rpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0038_sqliteclient_rpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0038_sqliteclient_rpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0039_sqliteclient_lpop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lpop', {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0039_sqliteclient_lpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0039_sqliteclient_lpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0039_sqliteclient_lpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0039_sqliteclient_lpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0040_sqliteclient_rpop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.rpop', {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0040_sqliteclient_rpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0040_sqliteclient_rpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0040_sqliteclient_rpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0040_sqliteclient_rpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0041_sqliteclient_lrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lrange', {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0041_sqliteclient_lrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0041_sqliteclient_lrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0041_sqliteclient_lrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0041_sqliteclient_lrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0042_sqliteclient_llen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.llen', {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0042_sqliteclient_llen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0042_sqliteclient_llen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0042_sqliteclient_llen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0042_sqliteclient_llen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0043_sqliteclient_lindex() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lindex', {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0043_sqliteclient_lindex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0043_sqliteclient_lindex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0043_sqliteclient_lindex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0043_sqliteclient_lindex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0044_sqliteclient_lset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lset', {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0044_sqliteclient_lset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0044_sqliteclient_lset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0044_sqliteclient_lset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0044_sqliteclient_lset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0045_sqliteclient_ltrim() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.ltrim', {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0045_sqliteclient_ltrim() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0045_sqliteclient_ltrim() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0045_sqliteclient_ltrim() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0045_sqliteclient_ltrim() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0046_sqliteclient_lrem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lrem', {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0046_sqliteclient_lrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0046_sqliteclient_lrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0046_sqliteclient_lrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0046_sqliteclient_lrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0047_sqliteclient__s_op() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._s_op', {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1})


def test_behavior_positive_1__0047_sqliteclient__s_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0047_sqliteclient__s_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0047_sqliteclient__s_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0047_sqliteclient__s_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0048_sqliteclient__s_op_set() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._s_op_set', {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1})


def test_behavior_positive_1__0048_sqliteclient__s_op_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0048_sqliteclient__s_op_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0048_sqliteclient__s_op_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0048_sqliteclient__s_op_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._s_op_set', 'is_async': False, 'signature': '(self, key, op_func, default = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0049_sqliteclient_sadd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.sadd', {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0049_sqliteclient_sadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0049_sqliteclient_sadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0049_sqliteclient_sadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0049_sqliteclient_sadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0050_sqliteclient_srem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.srem', {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0050_sqliteclient_srem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0050_sqliteclient_srem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0050_sqliteclient_srem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0050_sqliteclient_srem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0051_sqliteclient_smembers() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.smembers', {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0051_sqliteclient_smembers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0051_sqliteclient_smembers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0051_sqliteclient_smembers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0051_sqliteclient_smembers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0052_sqliteclient_sismember() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.sismember', {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0052_sqliteclient_sismember() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0052_sqliteclient_sismember() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0052_sqliteclient_sismember() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0052_sqliteclient_sismember() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0053_sqliteclient_scard() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.scard', {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0053_sqliteclient_scard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0053_sqliteclient_scard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0053_sqliteclient_scard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0053_sqliteclient_scard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0054_sqliteclient_spop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.spop', {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0054_sqliteclient_spop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0054_sqliteclient_spop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0054_sqliteclient_spop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0054_sqliteclient_spop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0055_sqliteclient__multi_set_op() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._multi_set_op', {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1})


def test_behavior_positive_1__0055_sqliteclient__multi_set_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0055_sqliteclient__multi_set_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0055_sqliteclient__multi_set_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0055_sqliteclient__multi_set_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._multi_set_op', 'is_async': False, 'signature': '(self, keys, op_func)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0056_sqliteclient_sinter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.sinter', {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0056_sqliteclient_sinter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0056_sqliteclient_sinter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0056_sqliteclient_sinter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0056_sqliteclient_sinter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0057_sqliteclient_sunion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.sunion', {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0057_sqliteclient_sunion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0057_sqliteclient_sunion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0057_sqliteclient_sunion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0057_sqliteclient_sunion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0058_sqliteclient_sdiff() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.sdiff', {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0058_sqliteclient_sdiff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0058_sqliteclient_sdiff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0058_sqliteclient_sdiff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0058_sqliteclient_sdiff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0059_sqliteclient__z_op() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient._z_op', {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1})


def test_behavior_positive_1__0059_sqliteclient__z_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0059_sqliteclient__z_op() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0059_sqliteclient__z_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0059_sqliteclient__z_op() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient._z_op', 'is_async': False, 'signature': '(self, key, op_func)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0060_sqliteclient_zadd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.zadd', {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1})


def test_behavior_positive_1__0060_sqliteclient_zadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0060_sqliteclient_zadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0060_sqliteclient_zadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0060_sqliteclient_zadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0061_sqliteclient_zrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.zrange', {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0061_sqliteclient_zrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0061_sqliteclient_zrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0061_sqliteclient_zrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0061_sqliteclient_zrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0062_sqliteclient_zrevrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.zrevrange', {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0062_sqliteclient_zrevrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0062_sqliteclient_zrevrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0062_sqliteclient_zrevrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0062_sqliteclient_zrevrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0063_sqliteclient_zcard() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.zcard', {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0063_sqliteclient_zcard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0063_sqliteclient_zcard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0063_sqliteclient_zcard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0063_sqliteclient_zcard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0064_sqliteclient_zscore() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.zscore', {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1})


def test_behavior_positive_1__0064_sqliteclient_zscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0064_sqliteclient_zscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0064_sqliteclient_zscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0064_sqliteclient_zscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0065_sqliteclient_pipeline() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.pipeline', {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0065_sqliteclient_pipeline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0065_sqliteclient_pipeline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0065_sqliteclient_pipeline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0065_sqliteclient_pipeline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0066_sqliteclient_execute() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.execute', {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0066_sqliteclient_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0066_sqliteclient_execute() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0066_sqliteclient_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0066_sqliteclient_execute() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.execute', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0067_sqliteclient_lock() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.lock', {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1})


def test_behavior_positive_1__0067_sqliteclient_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0067_sqliteclient_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0067_sqliteclient_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0067_sqliteclient_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0068_sqliteclient_publish() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.publish', {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1})


def test_behavior_positive_1__0068_sqliteclient_publish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0068_sqliteclient_publish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0068_sqliteclient_publish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0068_sqliteclient_publish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.publish', 'is_async': False, 'signature': '(self, channel, message)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0069_sqliteclient_subscribe() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.subscribe', {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1})


def test_behavior_positive_1__0069_sqliteclient_subscribe() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0069_sqliteclient_subscribe() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0069_sqliteclient_subscribe() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0069_sqliteclient_subscribe() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.subscribe', 'is_async': False, 'signature': '(self, *channels)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0070_sqliteclient_get_or_set() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.get_or_set', {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1})


def test_behavior_positive_1__0070_sqliteclient_get_or_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0070_sqliteclient_get_or_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0070_sqliteclient_get_or_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0070_sqliteclient_get_or_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.get_or_set', 'is_async': False, 'signature': '(self, key, func, ex = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0071_sqliteclient_cache() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.cache', {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1})


def test_behavior_positive_1__0071_sqliteclient_cache() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0071_sqliteclient_cache() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0071_sqliteclient_cache() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0071_sqliteclient_cache() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.cache', 'is_async': False, 'signature': '(self, key, ex = 3600)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0072_sqliteclient_rate_limit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SQLiteClient.rate_limit', {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0072_sqliteclient_rate_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0072_sqliteclient_rate_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0072_sqliteclient_rate_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0072_sqliteclient_rate_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SQLiteClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0073_redisclient___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.__init__', {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1})


def test_behavior_positive_1__0073_redisclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0073_redisclient___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0073_redisclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0073_redisclient___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.__init__', 'is_async': False, 'signature': "(self, host: str = 'localhost', port: int = 6379, password: str = None, db: int = 0, decode_responses: bool = True, max_connections: int = 10, **kwargs)", 'occurrence': 1}, variant=2)


def test_function_snapshot__0074_redisclient__test_connection() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient._test_connection', {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0074_redisclient__test_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0074_redisclient__test_connection() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0074_redisclient__test_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0074_redisclient__test_connection() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient._test_connection', 'is_async': False, 'signature': '(self) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0075_redisclient_close() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.close', {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0075_redisclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0075_redisclient_close() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0075_redisclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0075_redisclient_close() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.close', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0076_redisclient_exists() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.exists', {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0076_redisclient_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0076_redisclient_exists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0076_redisclient_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0076_redisclient_exists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.exists', 'is_async': False, 'signature': '(self, key: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0077_redisclient_delete() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.delete', {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0077_redisclient_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0077_redisclient_delete() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0077_redisclient_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0077_redisclient_delete() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.delete', 'is_async': False, 'signature': '(self, *keys: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0078_redisclient_expire() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.expire', {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0078_redisclient_expire() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0078_redisclient_expire() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0078_redisclient_expire() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0078_redisclient_expire() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire', 'is_async': False, 'signature': '(self, key: str, seconds: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0079_redisclient_expire_at() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.expire_at', {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0079_redisclient_expire_at() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0079_redisclient_expire_at() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0079_redisclient_expire_at() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0079_redisclient_expire_at() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.expire_at', 'is_async': False, 'signature': '(self, key: str, timestamp: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0080_redisclient_ttl() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.ttl', {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0080_redisclient_ttl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0080_redisclient_ttl() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0080_redisclient_ttl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0080_redisclient_ttl() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ttl', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0081_redisclient_keys() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.keys', {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1})


def test_behavior_positive_1__0081_redisclient_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0081_redisclient_keys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0081_redisclient_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0081_redisclient_keys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.keys', 'is_async': False, 'signature': "(self, pattern: str = '*') -> List[str]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0082_redisclient_rename() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.rename', {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0082_redisclient_rename() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0082_redisclient_rename() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0082_redisclient_rename() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0082_redisclient_rename() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rename', 'is_async': False, 'signature': '(self, old_key: str, new_key: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0083_redisclient_type() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.type', {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0083_redisclient_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0083_redisclient_type() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0083_redisclient_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0083_redisclient_type() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.type', 'is_async': False, 'signature': '(self, key: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0084_redisclient_set() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.set', {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0084_redisclient_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0084_redisclient_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0084_redisclient_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0084_redisclient_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.set', 'is_async': False, 'signature': '(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0085_redisclient_get() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.get', {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0085_redisclient_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0085_redisclient_get() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0085_redisclient_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0085_redisclient_get() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get', 'is_async': False, 'signature': '(self, key: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0086_redisclient_setex() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.setex', {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0086_redisclient_setex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0086_redisclient_setex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0086_redisclient_setex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0086_redisclient_setex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setex', 'is_async': False, 'signature': '(self, key: str, seconds: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0087_redisclient_setnx() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.setnx', {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0087_redisclient_setnx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0087_redisclient_setnx() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0087_redisclient_setnx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0087_redisclient_setnx() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.setnx', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0088_redisclient_incr() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.incr', {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0088_redisclient_incr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0088_redisclient_incr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0088_redisclient_incr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0088_redisclient_incr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.incr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0089_redisclient_decr() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.decr', {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0089_redisclient_decr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0089_redisclient_decr() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0089_redisclient_decr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0089_redisclient_decr() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.decr', 'is_async': False, 'signature': '(self, key: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0090_redisclient_mset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.mset', {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0090_redisclient_mset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0090_redisclient_mset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0090_redisclient_mset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0090_redisclient_mset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mset', 'is_async': False, 'signature': '(self, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0091_redisclient_mget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.mget', {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0091_redisclient_mget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0091_redisclient_mget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0091_redisclient_mget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0091_redisclient_mget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.mget', 'is_async': False, 'signature': '(self, keys: List[str]) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0092_redisclient_hset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hset', {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0092_redisclient_hset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0092_redisclient_hset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0092_redisclient_hset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0092_redisclient_hset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hset', 'is_async': False, 'signature': '(self, key: str, field: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0093_redisclient_hget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hget', {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0093_redisclient_hget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0093_redisclient_hget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0093_redisclient_hget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0093_redisclient_hget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hget', 'is_async': False, 'signature': '(self, key: str, field: str, default: Any = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0094_redisclient_hmset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hmset', {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0094_redisclient_hmset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0094_redisclient_hmset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0094_redisclient_hmset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0094_redisclient_hmset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmset', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[str, Any]) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0095_redisclient_hmget() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hmget', {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0095_redisclient_hmget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0095_redisclient_hmget() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0095_redisclient_hmget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0095_redisclient_hmget() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hmget', 'is_async': False, 'signature': '(self, key: str, fields: List[str]) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0096_redisclient_hgetall() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hgetall', {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0096_redisclient_hgetall() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0096_redisclient_hgetall() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0096_redisclient_hgetall() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0096_redisclient_hgetall() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hgetall', 'is_async': False, 'signature': '(self, key: str) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0097_redisclient_hdel() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hdel', {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0097_redisclient_hdel() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0097_redisclient_hdel() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0097_redisclient_hdel() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0097_redisclient_hdel() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hdel', 'is_async': False, 'signature': '(self, key: str, *fields: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0098_redisclient_hexists() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hexists', {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0098_redisclient_hexists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0098_redisclient_hexists() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0098_redisclient_hexists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0098_redisclient_hexists() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hexists', 'is_async': False, 'signature': '(self, key: str, field: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0099_redisclient_hkeys() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hkeys', {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0099_redisclient_hkeys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0099_redisclient_hkeys() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0099_redisclient_hkeys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0099_redisclient_hkeys() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hkeys', 'is_async': False, 'signature': '(self, key: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0100_redisclient_hvals() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hvals', {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0100_redisclient_hvals() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0100_redisclient_hvals() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0100_redisclient_hvals() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0100_redisclient_hvals() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hvals', 'is_async': False, 'signature': '(self, key: str) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0101_redisclient_hlen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hlen', {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0101_redisclient_hlen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0101_redisclient_hlen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0101_redisclient_hlen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0101_redisclient_hlen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hlen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0102_redisclient_hincrby() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.hincrby', {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1})


def test_behavior_positive_1__0102_redisclient_hincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0102_redisclient_hincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0102_redisclient_hincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0102_redisclient_hincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.hincrby', 'is_async': False, 'signature': '(self, key: str, field: str, amount: int = 1) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0103_redisclient_lpush() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lpush', {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0103_redisclient_lpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0103_redisclient_lpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0103_redisclient_lpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0103_redisclient_lpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0104_redisclient_rpush() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.rpush', {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0104_redisclient_rpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0104_redisclient_rpush() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0104_redisclient_rpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0104_redisclient_rpush() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpush', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0105_redisclient_lpop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lpop', {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0105_redisclient_lpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0105_redisclient_lpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0105_redisclient_lpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0105_redisclient_lpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0106_redisclient_rpop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.rpop', {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0106_redisclient_rpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0106_redisclient_rpop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0106_redisclient_rpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0106_redisclient_rpop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rpop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, List[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0107_redisclient_lrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lrange', {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0107_redisclient_lrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0107_redisclient_lrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0107_redisclient_lrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0107_redisclient_lrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0108_redisclient_llen() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.llen', {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0108_redisclient_llen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0108_redisclient_llen() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0108_redisclient_llen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0108_redisclient_llen() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.llen', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0109_redisclient_lindex() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lindex', {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0109_redisclient_lindex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0109_redisclient_lindex() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0109_redisclient_lindex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0109_redisclient_lindex() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lindex', 'is_async': False, 'signature': '(self, key: str, index: int) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0110_redisclient_lset() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lset', {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0110_redisclient_lset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0110_redisclient_lset() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0110_redisclient_lset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0110_redisclient_lset() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lset', 'is_async': False, 'signature': '(self, key: str, index: int, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0111_redisclient_ltrim() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.ltrim', {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0111_redisclient_ltrim() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0111_redisclient_ltrim() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0111_redisclient_ltrim() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0111_redisclient_ltrim() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.ltrim', 'is_async': False, 'signature': '(self, key: str, start: int, end: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0112_redisclient_lrem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lrem', {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0112_redisclient_lrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0112_redisclient_lrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0112_redisclient_lrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0112_redisclient_lrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lrem', 'is_async': False, 'signature': '(self, key: str, count: int, value: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0113_redisclient_sadd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.sadd', {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0113_redisclient_sadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0113_redisclient_sadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0113_redisclient_sadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0113_redisclient_sadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sadd', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0114_redisclient_srem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.srem', {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0114_redisclient_srem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0114_redisclient_srem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0114_redisclient_srem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0114_redisclient_srem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.srem', 'is_async': False, 'signature': '(self, key: str, *values: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0115_redisclient_smembers() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.smembers', {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0115_redisclient_smembers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0115_redisclient_smembers() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0115_redisclient_smembers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0115_redisclient_smembers() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.smembers', 'is_async': False, 'signature': '(self, key: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0116_redisclient_sismember() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.sismember', {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0116_redisclient_sismember() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0116_redisclient_sismember() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0116_redisclient_sismember() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0116_redisclient_sismember() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sismember', 'is_async': False, 'signature': '(self, key: str, value: Any) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0117_redisclient_scard() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.scard', {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0117_redisclient_scard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0117_redisclient_scard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0117_redisclient_scard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0117_redisclient_scard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.scard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0118_redisclient_spop() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.spop', {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1})


def test_behavior_positive_1__0118_redisclient_spop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0118_redisclient_spop() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0118_redisclient_spop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0118_redisclient_spop() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.spop', 'is_async': False, 'signature': '(self, key: str, count: int = 1) -> Union[Any, Set[Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0119_redisclient_sinter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.sinter', {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0119_redisclient_sinter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0119_redisclient_sinter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0119_redisclient_sinter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0119_redisclient_sinter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sinter', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0120_redisclient_sunion() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.sunion', {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0120_redisclient_sunion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0120_redisclient_sunion() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0120_redisclient_sunion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0120_redisclient_sunion() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sunion', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0121_redisclient_sdiff() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.sdiff', {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1})


def test_behavior_positive_1__0121_redisclient_sdiff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0121_redisclient_sdiff() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0121_redisclient_sdiff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0121_redisclient_sdiff() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.sdiff', 'is_async': False, 'signature': '(self, *keys: str) -> Set[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0122_redisclient_zadd() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zadd', {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1})


def test_behavior_positive_1__0122_redisclient_zadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0122_redisclient_zadd() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0122_redisclient_zadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0122_redisclient_zadd() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zadd', 'is_async': False, 'signature': '(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0123_redisclient_zrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zrange', {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0123_redisclient_zrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0123_redisclient_zrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0123_redisclient_zrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0123_redisclient_zrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0124_redisclient_zrevrange() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zrevrange', {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1})


def test_behavior_positive_1__0124_redisclient_zrevrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0124_redisclient_zrevrange() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0124_redisclient_zrevrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0124_redisclient_zrevrange() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrevrange', 'is_async': False, 'signature': '(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0125_redisclient_zrangebyscore() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zrangebyscore', {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1})


def test_behavior_positive_1__0125_redisclient_zrangebyscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0125_redisclient_zrangebyscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0125_redisclient_zrangebyscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0125_redisclient_zrangebyscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrangebyscore', 'is_async': False, 'signature': "(self, key: str, min_score: float = float('-inf'), max_score: float = float('inf'), withscores: bool = False, offset: int = None, num: int = None) -> List[Any]", 'occurrence': 1}, variant=2)


def test_function_snapshot__0126_redisclient_zscore() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zscore', {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1})


def test_behavior_positive_1__0126_redisclient_zscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0126_redisclient_zscore() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0126_redisclient_zscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0126_redisclient_zscore() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zscore', 'is_async': False, 'signature': '(self, key: str, member: Any) -> Optional[float]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0127_redisclient_zcard() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zcard', {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1})


def test_behavior_positive_1__0127_redisclient_zcard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0127_redisclient_zcard() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0127_redisclient_zcard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0127_redisclient_zcard() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zcard', 'is_async': False, 'signature': '(self, key: str) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0128_redisclient_zrem() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zrem', {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0128_redisclient_zrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0128_redisclient_zrem() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0128_redisclient_zrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0128_redisclient_zrem() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zrem', 'is_async': False, 'signature': '(self, key: str, *members: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0129_redisclient_zincrby() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.zincrby', {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1})


def test_behavior_positive_1__0129_redisclient_zincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0129_redisclient_zincrby() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0129_redisclient_zincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0129_redisclient_zincrby() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.zincrby', 'is_async': False, 'signature': '(self, key: str, amount: float, member: Any) -> float', 'occurrence': 1}, variant=2)


def test_function_snapshot__0130_redisclient_pipeline() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.pipeline', {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1})


def test_behavior_positive_1__0130_redisclient_pipeline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0130_redisclient_pipeline() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0130_redisclient_pipeline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0130_redisclient_pipeline() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.pipeline', 'is_async': False, 'signature': '(self)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0131_redisclient_transaction() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.transaction', {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1})


def test_behavior_positive_1__0131_redisclient_transaction() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0131_redisclient_transaction() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0131_redisclient_transaction() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0131_redisclient_transaction() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.transaction', 'is_async': False, 'signature': '(self, func, *watches, **kwargs)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0132_redisclient_lock() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.lock', {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1})


def test_behavior_positive_1__0132_redisclient_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0132_redisclient_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0132_redisclient_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0132_redisclient_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.lock', 'is_async': False, 'signature': '(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock', 'occurrence': 1}, variant=2)


def test_function_snapshot__0133_redisclient_publish() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.publish', {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1})


def test_behavior_positive_1__0133_redisclient_publish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0133_redisclient_publish() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0133_redisclient_publish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0133_redisclient_publish() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.publish', 'is_async': False, 'signature': '(self, channel: str, message: Any) -> int', 'occurrence': 1}, variant=2)


def test_function_snapshot__0134_redisclient_subscribe() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.subscribe', {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1})


def test_behavior_positive_1__0134_redisclient_subscribe() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0134_redisclient_subscribe() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0134_redisclient_subscribe() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0134_redisclient_subscribe() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.subscribe', 'is_async': False, 'signature': '(self, *channels: str)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0135_redisclient_get_or_set() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.get_or_set', {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1})


def test_behavior_positive_1__0135_redisclient_get_or_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0135_redisclient_get_or_set() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0135_redisclient_get_or_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0135_redisclient_get_or_set() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.get_or_set', 'is_async': False, 'signature': '(self, key: str, func, ex: int = None) -> Any', 'occurrence': 1}, variant=2)


def test_function_snapshot__0136_redisclient_cache() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.cache', {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1})


def test_behavior_positive_1__0136_redisclient_cache() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0136_redisclient_cache() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0136_redisclient_cache() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0136_redisclient_cache() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.cache', 'is_async': False, 'signature': '(self, key: str, ex: int = 3600)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0137_redisclient_rate_limit() -> None:
    assert_function_snapshot(SOURCE_FILE, 'RedisClient.rate_limit', {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0137_redisclient_rate_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0137_redisclient_rate_limit() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0137_redisclient_rate_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0137_redisclient_rate_limit() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'RedisClient.rate_limit', 'is_async': False, 'signature': '(self, key: str, limit: int, window: int) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0138_get_database_client_singleton_lock() -> None:
    assert_function_snapshot(SOURCE_FILE, '_get_database_client_singleton_lock', {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1})


def test_behavior_positive_1__0138_get_database_client_singleton_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0138_get_database_client_singleton_lock() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0138_get_database_client_singleton_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0138_get_database_client_singleton_lock() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_get_database_client_singleton_lock', 'is_async': False, 'signature': '() -> threading.Lock', 'occurrence': 1}, variant=2)


def test_function_snapshot__0139_create_database_client() -> None:
    assert_function_snapshot(SOURCE_FILE, '_create_database_client', {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0139_create_database_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0139_create_database_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0139_create_database_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0139_create_database_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': '_create_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_function_snapshot__0140_get_database_client() -> None:
    assert_function_snapshot(SOURCE_FILE, 'get_database_client', {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1})


def test_behavior_positive_1__0140_get_database_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0140_get_database_client() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0140_get_database_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0140_get_database_client() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'get_database_client', 'is_async': False, 'signature': '()', 'occurrence': 1}, variant=2)
