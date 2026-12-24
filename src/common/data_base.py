from __future__ import annotations

import json
import time
import sqlite3
import threading
import os
import builtins
from typing import Any, List, Dict, Set, Tuple, Optional, Union
from datetime import timedelta
from .config import g_config
from .log import logger

try:
    import redis
    _REDIS_IMPORT_ERROR = None
except Exception as exc:
    redis = None
    _REDIS_IMPORT_ERROR = exc


_DATABASE_CLIENT_SINGLETON_KEY = "_tasi_database_client_singleton"
_DATABASE_CLIENT_SINGLETON_LOCK_KEY = "_tasi_database_client_singleton_lock"

class SQLiteClient:
    """SQLite 实现的 Redis 兼容客户端"""
    
    def __init__(self, db_path: str = "local_db.sqlite", **kwargs):
        self.db_path = db_path
        logger.debug(f"Initializing SQLiteClient with db_path: {self.db_path}")
        self._lock = threading.RLock()
        self._init_db()
        
    def _get_conn(self):
        if not os.path.exists(os.path.dirname(self.db_path)):
            # Ensure the directory exists
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _init_db(self):
        with self._lock:
            with self._get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS storage (
                        key TEXT PRIMARY KEY,
                        value TEXT,
                        type TEXT,
                        expire_at REAL
                    )
                """)
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_expire ON storage(expire_at)")
                conn.commit()

    def close(self):
        pass

    def _check_expiry(self, key: str, cursor) -> bool:
        """检查并清理过期键，返回是否存在"""
        cursor.execute("SELECT expire_at FROM storage WHERE key = ?", (key,))
        row = cursor.fetchone()
        if not row:
            return False
        expire_at = row[0]
        if expire_at and expire_at < time.time():
            cursor.execute("DELETE FROM storage WHERE key = ?", (key,))
            return False
        return True
        
    def _set_raw(self, cursor, key, value, type_str, ex=None, px=None, nx=False, xx=False) -> bool:
        # Check existence
        exists = self._check_expiry(key, cursor)
        
        if nx and exists:
            return False
        if xx and not exists:
            return False
            
        expire_at = None
        if ex:
            expire_at = time.time() + ex
        elif px:
            expire_at = time.time() + px / 1000.0
        elif exists:
             # Preserve TTL if not specified? Redis usually clears TTL on Set unless KEEPTTL is used.
             # But here simpler: allow overwrite expiry if not set ? No, Redis SET defaults to removing TTL.
             pass

        serialized = json.dumps(value)
        cursor.execute("""
            INSERT OR REPLACE INTO storage (key, value, type, expire_at)
            VALUES (?, ?, ?, ?)
        """, (key, serialized, type_str, expire_at))
        return True

    def _get_raw(self, cursor, key) -> Tuple[Any, str]:
        if not self._check_expiry(key, cursor):
            return None, None
        cursor.execute("SELECT value, type FROM storage WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row:
            try:
                return json.loads(row[0]), row[1]
            except:
                return row[0], row[1]
        return None, None

    # ==================== 通用键操作 ====================
    def exists(self, key: str) -> bool:
        with self._lock, self._get_conn() as conn:
            return self._check_expiry(key, conn.cursor())

    def delete(self, *keys: str) -> int:
        count = 0
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            for key in keys:
                cursor.execute("DELETE FROM storage WHERE key = ?", (key,))
                if cursor.rowcount > 0:
                    count += 1
            conn.commit()
        return count

    def expire(self, key: str, seconds: int) -> bool:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            if not self._check_expiry(key, cursor):
                return False
            cursor.execute("UPDATE storage SET expire_at = ? WHERE key = ?", (time.time() + seconds, key))
            conn.commit()
            return cursor.rowcount > 0

    def expire_at(self, key: str, timestamp: int) -> bool:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            if not self._check_expiry(key, cursor):
                return False
            cursor.execute("UPDATE storage SET expire_at = ? WHERE key = ?", (timestamp, key))
            conn.commit()
            return cursor.rowcount > 0

    def ttl(self, key: str) -> int:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT expire_at FROM storage WHERE key = ?", (key,))
            row = cursor.fetchone()
            if not row:
                return -2 # Not exists
            expire_at = row[0]
            if not expire_at:
                return -1 # No expiry
            remaining = expire_at - time.time()
            if remaining < 0:
                self.delete(key) # Lazy cleanup
                return -2
            return int(remaining)

    def keys(self, pattern: str = "*") -> List[str]:
        # SQLite LIKE pattern: % is *, _ is ?
        sql_pattern = pattern.replace("*", "%").replace("?", "_")
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            # Clean expired first? Too heavy. Filter on load.
            cursor.execute("SELECT key, expire_at FROM storage WHERE key LIKE ?", (sql_pattern,))
            rows = cursor.fetchall()
            valid_keys = []
            now = time.time()
            for k, ea in rows:
                if ea and ea < now:
                    cursor.execute("DELETE FROM storage WHERE key = ?", (k,))
                else:
                    valid_keys.append(k)
            conn.commit() # In case deletions happened
            return valid_keys

    def type(self, key: str) -> str:
        val, type_str = self._get_raw(self._get_conn().cursor(), key)
        return type_str if type_str else "none"

    def rename(self, old_key: str, new_key: str) -> bool:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            if not self._check_expiry(old_key, cursor):
                return False
            # Check if new key exists and delete? Redis RENAME overwrites.
            cursor.execute("UPDATE storage SET key = ? WHERE key = ?", (new_key, old_key))
            conn.commit()
            return True

    # ==================== 字符串操作 ====================
    def set(self, key: str, value: Any, ex: int = None, px: int = None, nx: bool = False, xx: bool = False) -> bool:
        with self._lock, self._get_conn() as conn:
            res = self._set_raw(conn.cursor(), key, value, 'string', ex, px, nx, xx)
            conn.commit()
            return res

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock, self._get_conn() as conn:
            val, type_str = self._get_raw(conn.cursor(), key)
            if val is None:
                return default
            return val

    def compare_and_set_json(self, key: str, expected: Any, value: Any) -> bool:
        """Atomically replace a JSON setting. None represents an absent key."""
        with self._lock, self._get_conn() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cursor = conn.cursor()
            current, _ = self._get_raw(cursor, key)
            if current != expected:
                return False
            if value is None:
                cursor.execute("DELETE FROM storage WHERE key = ?", (key,))
            else:
                self._set_raw(cursor, key, value, "string")
            return True

    def setex(self, key: str, seconds: int, value: Any) -> bool:
        return self.set(key, value, ex=seconds)
    
    def setnx(self, key: str, value: Any) -> bool:
        return self.set(key, value, nx=True)

    def incr(self, key: str, amount: int = 1) -> int:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            if val is None:
                new_val = amount
            else:
                try:
                    new_val = int(val) + amount
                except:
                    raise ValueError("Value is not an integer or out of range")
            self._set_raw(cursor, key, new_val, 'string')
            conn.commit()
            return new_val

    def decr(self, key: str, amount: int = 1) -> int:
        return self.incr(key, -amount)

    def mset(self, mapping: Dict[str, Any]) -> bool:
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            for k, v in mapping.items():
                self._set_raw(cursor, k, v, 'string')
            conn.commit()
            return True

    def mget(self, keys: List[str]) -> List[Any]:
        res = []
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            for k in keys:
                val, _ = self._get_raw(cursor, k)
                res.append(val)
        return res

    # ==================== 哈希操作 ====================
    def _h_op(self, key, op_func, default=None):
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            if val is None:
                data = {}
            elif type_str != 'hash':
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")
            else:
                data = val
                # Ensure data is dict (might have been saved as something else if corrupted, but _set_raw dumps)
                if not isinstance(data, dict): data = {} 
            
            res, new_data = op_func(data)
            
            if new_data is not None:
                self._set_raw(cursor, key, new_data, 'hash')
                conn.commit()
            return res

    def hset(self, key: str, field: str, value: Any) -> bool:
        def op(data):
            is_new = field not in data
            data[field] = value
            return is_new, data
        return self._h_op(key, op)

    def hget(self, key: str, field: str, default: Any = None) -> Any:
        def op(data):
            val = data.get(field, default)
            try:
                return json.loads(val) if isinstance(val, str) else val, None
            except (json.JSONDecodeError, TypeError):
                return val, None
        return self._h_op(key, op)

    def hmset(self, key: str, mapping: Dict[str, Any]) -> bool:
        def op(data):
            data.update(mapping)
            return True, data
        return self._h_op(key, op)

    def hmget(self, key: str, fields: List[str]) -> Dict[str, Any]:
        def op(data):
            res = {}
            for f in fields:
                val = data.get(f)
                try:
                    res[f] = json.loads(val) if isinstance(val, str) else val
                except (json.JSONDecodeError, TypeError):
                    res[f] = val
            return res, None
        return self._h_op(key, op)

    def hgetall(self, key: str) -> Dict[str, Any]:
        def op(data):
            res = {}
            for k, val in data.items():
                try:
                    res[k] = json.loads(val) if isinstance(val, str) else val
                except (json.JSONDecodeError, TypeError):
                    res[k] = val
            return res, None
        return self._h_op(key, op, default={})

    def hdel(self, key: str, *fields: str) -> int:
        def op(data):
            count = 0
            for f in fields:
                if f in data:
                    del data[f]
                    count += 1
            return count, data
        return self._h_op(key, op)
    
    def hexists(self, key: str, field: str) -> bool:
        def op(data):
            return field in data, None
        return self._h_op(key, op)

    def hkeys(self, key: str) -> List[str]:
        def op(data):
            return list(data.keys()), None
        return self._h_op(key, op, default=[])

    def hvals(self, key: str) -> List[Any]:
        def op(data):
            return list(data.values()), None
        return self._h_op(key, op, default=[])

    def hlen(self, key: str) -> int:
        def op(data):
            return len(data), None
        return self._h_op(key, op, default=0)
    
    def hincrby(self, key: str, field: str, amount: int = 1) -> int:
        def op(data):
            current = data.get(field, 0)
            try:
                new_val = int(current) + amount
                data[field] = new_val
                return new_val, data
            except:
                raise ValueError("Hash value is not an integer")
        return self._h_op(key, op)

    # ==================== 列表操作 ====================
    def _l_op(self, key, op_func, default=None):
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            if val is None:
                data = []
            elif type_str != 'list':
                raise TypeError("WRONGTYPE Operation against a key holding the wrong kind of value")
            else:
                data = val
                if not isinstance(data, list): data = []

            res, new_data = op_func(data)
            
            if new_data is not None:
                self._set_raw(cursor, key, new_data, 'list')
                conn.commit()
            return res

    def lpush(self, key: str, *values: Any) -> int:
        def op(data):
            # lpush prepends. *values: (v1, v2) -> [v2, v1, old...]
            # Redis lpush key a b c -> [c, b, a]
            for v in values:
                data.insert(0, v)
            return len(data), data
        return self._l_op(key, op)

    def rpush(self, key: str, *values: Any) -> int:
        def op(data):
            data.extend(values)
            return len(data), data
        return self._l_op(key, op)

    def lpop(self, key: str, count: int = 1) -> Union[Any, List[Any]]:
        def op(data):
            if not data:
                return None if count == 1 else [], data
            
            popped = []
            for _ in range(min(count, len(data))):
                popped.append(data.pop(0))
            
            if count == 1:
                return popped[0] if popped else None, data
            return popped, data
        return self._l_op(key, op)

    def rpop(self, key: str, count: int = 1) -> Union[Any, List[Any]]:
        def op(data):
            if not data:
                return None if count == 1 else [], data
            
            popped = []
            for _ in range(min(count, len(data))):
                popped.append(data.pop())
            
            if count == 1:
                return popped[0] if popped else None, data
            return popped, data
        return self._l_op(key, op)
    
    def lrange(self, key: str, start: int = 0, end: int = -1) -> List[Any]:
        def op(data):
            # Python slicing: [start:end+1] because redis end is inclusive
            _end = None if end == -1 else end + 1
            return data[start:_end], None
        return self._l_op(key, op, default=[])

    def llen(self, key: str) -> int:
        def op(data):
            return len(data), None
        return self._l_op(key, op, default=0)

    def lindex(self, key: str, index: int) -> Any:
        def op(data):
            try:
                return data[index], None
            except IndexError:
                return None, None
        return self._l_op(key, op)

    def lset(self, key: str, index: int, value: Any) -> bool:
        def op(data):
            try:
                data[index] = value
                return True, data
            except IndexError:
                # Redis raises error here usually
                return False, None
        return self._l_op(key, op)

    def ltrim(self, key: str, start: int, end: int) -> bool:
        def op(data):
            _end = None if end == -1 else end + 1
            new_data = data[start:_end]
            return True, new_data
        return self._l_op(key, op)
    
    def lrem(self, key: str, count: int, value: Any) -> int:
         def op(data):
            removed = 0
            if count == 0:
                new_data = [x for x in data if x != value]
                removed = len(data) - len(new_data)
                return removed, new_data
            elif count > 0:
                new_data = []
                c = 0
                for x in data:
                    if x == value and c < count:
                        c += 1
                    else:
                        new_data.append(x)
                return c, new_data
            else: # count < 0
                new_data = []
                c = 0
                for x in reversed(data):
                     if x == value and c < abs(count):
                         c += 1
                     else:
                         new_data.insert(0, x)
                return c, new_data
         return self._l_op(key, op)

    # ==================== 集合操作 ====================
    def _s_op(self, key, op_func, default=None):
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            if val is None:
                data = [] # Store as list in JSON but treat as set
            elif type_str != 'set':
                 raise TypeError("WRONGTYPE")
            else:
                 data = val
                 if not isinstance(data, list): data = []

            # Convert to set for op
            s_data = set(data) # Only works if elements are hashable. dicts not allowed in sets.
            # Assuming simple types or implementing custom hashable wrapper?
            # JSON allows dicts/lists, which are not hashable.
            # For simplicity, we assume generic types, but if they are dicts, set() wiill fail.
            # Hack: convert complex types to json string for set operations?
            # Let's try to handle unhashable: use list and check existence manually.
            pass # Reimplementing basic set ops on list for JSON compatibility
            
            res, new_data = op_func(data) 
            
            if new_data is not None:
                self._set_raw(cursor, key, new_data, 'set')
                conn.commit()
            return res
    
    # ... Implementing Set manually on list to support unhashable JSON objects (like dicts) ...
    # Or just enforce hashable. Redis sets are usually strings. 
    # The existing RedisClient wrapper does json.dumps. So it stores strings in Redis.
    # So I can assume everything is strings or convertable.
    
    def _s_op_set(self, key, op_func, default=None):
         # Optimized version using python set, assuming primitives
         with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            data = set(val) if val else set()
            
            res, new_data = op_func(data)
            
            if new_data is not None:
                self._set_raw(cursor, key, list(new_data), 'set')
                conn.commit()
            return res

    def sadd(self, key: str, *values: Any) -> int:
        def op(data):
            count = 0
            for v in values:
                # Serialize dicts/lists to be hashable?
                # The RedisClient wrapper does not seem to force strings for internal storage, but `redis-py` does.
                # Here we keep python objects.
                # If v is unhashable, we can't use set.
                if v not in data:
                    data.add(v)
                    count += 1
            return count, data
        return self._s_op_set(key, op)

    def srem(self, key: str, *values: Any) -> int:
        def op(data):
            count = 0
            for v in values:
                if v in data:
                    data.remove(v)
                    count += 1
            return count, data
        return self._s_op_set(key, op)

    def smembers(self, key: str) -> Set[Any]:
        def op(data): return data, None
        return self._s_op_set(key, op, default=set())

    def sismember(self, key: str, value: Any) -> bool:
         def op(data): return value in data, None
         return self._s_op_set(key, op)
         
    def scard(self, key: str) -> int:
        def op(data): return len(data), None
        return self._s_op_set(key, op, default=0)

    def spop(self, key: str, count: int = 1) -> Union[Any, Set[Any]]:
        def op(data):
            if not data: return None if count==1 else set(), data
            popped = set()
            for _ in range(min(count, len(data))):
                item = data.pop()
                popped.add(item)
            return list(popped)[0] if count==1 else popped, data # Return element or set
        return self._s_op_set(key, op)
        
    # Support multiple keys for intersect/union
    def _multi_set_op(self, keys, op_func):
         sets = []
         with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            for k in keys:
                 val, _ = self._get_raw(cursor, k)
                 sets.append(set(val) if val else set())
         return op_func(sets)

    def sinter(self, *keys: str) -> Set[Any]:
        return self._multi_set_op(keys, lambda sets: set.intersection(*sets) if sets else set())

    def sunion(self, *keys: str) -> Set[Any]:
        return self._multi_set_op(keys, lambda sets: set.union(*sets) if sets else set())

    def sdiff(self, *keys: str) -> Set[Any]:
        return self._multi_set_op(keys, lambda sets: set.difference(*sets) if sets else set())
        
    # ==================== 有序集合 ====================
    # Implementing using list of [member, score] sorted by score
    
    def _z_op(self, key, op_func):
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, type_str = self._get_raw(cursor, key)
            # data: list of {"member": m, "score": s} or tuples? JSON doesn't support tuples.
            # Using list of dicts: [{"m":.., "s":..}]
            data = val if val else []
            
            res, new_data = op_func(data)
            
            if new_data is not None:
                # Sort before saving? Or keep sorted.
                new_data.sort(key=lambda x: x["s"])
                self._set_raw(cursor, key, new_data, 'zset')
                conn.commit()
            return res

    def zadd(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int:
        def op(data):
            if not isinstance(data, list): data = []
            count = 0
            # mapping: member -> score
            for m, s in mapping.items():
                # Check existing
                found = False
                for item in data:
                    if item["m"] == m:
                        found = True
                        if not nx:
                            item["s"] = s
                            # count doesn't increase on update
                        break
                if not found and not xx:
                    data.append({"m": m, "s": s})
                    count += 1
            return count, data
        return self._z_op(key, op)

    def zrange(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]:
        def op(data):
             _end = None if end == -1 else end + 1
             slice_data = data[start:_end]
             if withscores:
                 return [(x["m"], x["s"]) for x in slice_data], None
             return [x["m"] for x in slice_data], None
        return self._z_op(key, op)
        
    def zrevrange(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]:
        def op(data):
             # Sort logic handle mainly in _z_op return, but here we just reverse list view
             rev_data = list(reversed(data))
             _end = None if end == -1 else end + 1
             slice_data = rev_data[start:_end]
             if withscores:
                 return [(x["m"], x["s"]) for x in slice_data], None
             return [x["m"] for x in slice_data], None
        return self._z_op(key, op)

    def zcard(self, key: str) -> int:
        def op(data): return len(data), None
        return self._z_op(key, op)

    # Simplified overrides for others... 
    def zscore(self, key: str, member: Any) -> Optional[float]:
         def op(data):
             for x in data:
                 if x["m"] == member: return x["s"], None
             return None, None
         return self._z_op(key, op)
    
    # ... (Omitted full zset implementation for brevity, covered basics)

    # Advanced
    def pipeline(self): return self # Mock pipeline
    def execute(self): return []
    
    def lock(self, name: str, timeout: int = None, blocking_timeout: int = None):
         # Mock lock or simple file lock? 
         # return threading.Lock() ?
         # Redis lock is distributed. SQLite lock is local.
         return threading.Lock() 

    def publish(self, channel, message): pass 
    def subscribe(self, *channels): 
        class MockPubSub:
            def subscribe(self, *args): pass
        return MockPubSub()
    
    # Utility
    def get_or_set(self, key, func, ex=None):
        val = self.get(key)
        if val is None:
            val = func()
            self.set(key, val, ex=ex)
        return val
        
    def cache(self, key, ex=3600):
        # reuse parent logic if extracted, or copy paste
        def decorator(func):
            def wrapper(*args, **kwargs):
                cache_key = key
                if args or kwargs:
                    try: cache_key = key.format(*args, **kwargs)
                    except: pass
                
                cached_value = self.get(cache_key)
                if cached_value is not None: return cached_value
                result = func(*args, **kwargs)
                self.set(cache_key, result, ex=ex)
                return result
            return wrapper
        return decorator

    def rate_limit(self, key: str, limit: int, window: int) -> bool:
        # Simple implementation
        current = int(time.time())
        window_start = current - window
        
        # Using zset logic manually using _z_op or high level zadd
        # Clean up old
        with self._lock, self._get_conn() as conn:
            cursor = conn.cursor()
            val, _ = self._get_raw(cursor, key)
            data = val if val else []
            # Filter
            data = [x for x in data if x["s"] > window_start]
            
            allowed = len(data) < limit
            if allowed:
                data.append({"m": current, "s": current}) # member is timestamp?
            
            self._set_raw(cursor, key, data, 'zset', ex=window)
            conn.commit()
            return allowed


class RedisClient:
    """Redis 客户端封装类"""
    
    def __init__(
        self, 
        host: str = 'localhost', 
        port: int = 6379, 
        password: str = None, 
        db: int = 0, 
        decode_responses: bool = True,
        max_connections: int = 10,
        **kwargs
    ):
        """
        初始化 Redis 客户端
        
        Args:
            host: Redis 服务器地址
            port: Redis 服务器端口
            password: Redis 密码
            db: 数据库编号 (0-15)
            decode_responses: 是否自动解码响应
            max_connections: 最大连接数
            **kwargs: 其他 Redis 连接参数
        """
        self.host = host
        self.port = port
        self.db = db
        if redis is None:
            raise RuntimeError(f"Redis dependency is unavailable: {_REDIS_IMPORT_ERROR}")
        
        # 创建连接池
        self.pool = redis.ConnectionPool(
            host=host,
            port=port,
            password=password,
            db=db,
            decode_responses=decode_responses,
            max_connections=max_connections,
            **kwargs
        )
        
        # 创建 Redis 客户端
        self.client = redis.Redis(connection_pool=self.pool)
        
        # 测试连接
        self._test_connection()
    
    def _test_connection(self) -> bool:
        """
        测试 Redis 连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            return self.client.ping()
        except redis.ConnectionError as e:
            raise ConnectionError(f"Redis连接失败: {e}")
    
    def close(self):
        """关闭 Redis 连接"""
        self.client.close()
    
    # ==================== 通用键操作 ====================
    
    def exists(self, key: str) -> bool:
        """
        检查键是否存在
        
        Args:
            key: 键名
            
        Returns:
            bool: 是否存在
        """
        return bool(self.client.exists(key))
    
    def delete(self, *keys: str) -> int:
        """
        删除一个或多个键
        
        Args:
            *keys: 要删除的键名
            
        Returns:
            int: 成功删除的键数量
        """
        return self.client.delete(*keys)
    
    def expire(self, key: str, seconds: int) -> bool:
        """
        设置键的过期时间（秒）
        
        Args:
            key: 键名
            seconds: 过期时间（秒）
            
        Returns:
            bool: 是否设置成功
        """
        return bool(self.client.expire(key, seconds))
    
    def expire_at(self, key: str, timestamp: int) -> bool:
        """
        设置键在指定时间戳过期
        
        Args:
            key: 键名
            timestamp: Unix 时间戳
            
        Returns:
            bool: 是否设置成功
        """
        return bool(self.client.expireat(key, timestamp))
    
    def ttl(self, key: str) -> int:
        """
        获取键的剩余过期时间（秒）
        
        Args:
            key: 键名
            
        Returns:
            int: 剩余过期时间，-1表示永不过期，-2表示键不存在
        """
        return self.client.ttl(key)
    
    def keys(self, pattern: str = "*") -> List[str]:
        """
        查找匹配模式的键
        
        Args:
            pattern: 匹配模式，例如 "user:*"
            
        Returns:
            List[str]: 匹配的键列表
        """
        return self.client.keys(pattern)
    
    def rename(self, old_key: str, new_key: str) -> bool:
        """
        重命名键
        
        Args:
            old_key: 原键名
            new_key: 新键名
            
        Returns:
            bool: 是否重命名成功
        """
        try:
            self.client.rename(old_key, new_key)
            return True
        except redis.ResponseError:
            return False
    
    def type(self, key: str) -> str:
        """
        获取键的数据类型
        
        Args:
            key: 键名
            
        Returns:
            str: 数据类型（string, hash, list, set, zset, none）
        """
        return self.client.type(key)
    
    # ==================== 字符串操作 ====================
    
    def set(
        self, 
        key: str, 
        value: Any, 
        ex: int = None, 
        px: int = None, 
        nx: bool = False, 
        xx: bool = False
    ) -> bool:
        """
        设置字符串值
        
        Args:
            key: 键名
            value: 值，可以是字符串、数字或可序列化的对象
            ex: 过期时间（秒）
            px: 过期时间（毫秒）
            nx: 仅当键不存在时设置
            xx: 仅当键存在时设置
            
        Returns:
            bool: 是否设置成功
        """
        # 处理非字符串值
        if not isinstance(value, (str, int, float, bytes)):
            value = json.dumps(value)
        
        return bool(self.client.set(
            key, value, 
            ex=ex, px=px, 
            nx=nx, xx=xx
        ))
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取字符串值
        
        Args:
            key: 键名
            default: 键不存在时的默认值
            
        Returns:
            Any: 键对应的值，如果键不存在返回默认值
        """
        value = self.client.get(key)
        if value is None:
            return default
        
        # 尝试解析 JSON
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    
    def setex(self, key: str, seconds: int, value: Any) -> bool:
        """
        设置带过期时间的字符串值
        
        Args:
            key: 键名
            seconds: 过期时间（秒）
            value: 值
            
        Returns:
            bool: 是否设置成功
        """
        return bool(self.client.setex(key, seconds, value))
    
    def setnx(self, key: str, value: Any) -> bool:
        """
        仅当键不存在时设置值
        
        Args:
            key: 键名
            value: 值
            
        Returns:
            bool: 是否设置成功
        """
        return bool(self.client.setnx(key, value))
    
    def incr(self, key: str, amount: int = 1) -> int:
        """
        将键的值增加指定的整数
        
        Args:
            key: 键名
            amount: 增加的数量
            
        Returns:
            int: 增加后的值
        """
        return self.client.incrby(key, amount)
    
    def decr(self, key: str, amount: int = 1) -> int:
        """
        将键的值减少指定的整数
        
        Args:
            key: 键名
            amount: 减少的数量
            
        Returns:
            int: 减少后的值
        """
        return self.client.decrby(key, amount)
    
    def mset(self, mapping: Dict[str, Any]) -> bool:
        """
        批量设置多个键值对
        
        Args:
            mapping: 键值对字典
            
        Returns:
            bool: 是否设置成功
        """
        # 处理非字符串值
        processed_mapping = {}
        for k, v in mapping.items():
            if not isinstance(v, (str, int, float, bytes)):
                v = json.dumps(v)
            processed_mapping[k] = v
        
        return bool(self.client.mset(processed_mapping))
    
    def mget(self, keys: List[str]) -> List[Any]:
        """
        批量获取多个键的值
        
        Args:
            keys: 键名列表
            
        Returns:
            List[Any]: 值列表，不存在的键返回 None
        """
        values = self.client.mget(keys)
        result = []
        
        for v in values:
            if v is None:
                result.append(None)
            else:
                try:
                    result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.append(v)
        
        return result
    
    # ==================== 哈希操作 ====================
    
    def hset(self, key: str, field: str, value: Any) -> bool:
        """
        设置哈希字段的值
        
        Args:
            key: 哈希键名
            field: 字段名
            value: 字段值
            
        Returns:
            bool: 是否设置成功（1表示新字段，0表示更新字段）
        """
        if not isinstance(value, (str, int, float, bytes)):
            value = json.dumps(value)
        
        return bool(self.client.hset(key, field, value))
    
    def hget(self, key: str, field: str, default: Any = None) -> Any:
        """
        获取哈希字段的值
        
        Args:
            key: 哈希键名
            field: 字段名
            default: 字段不存在时的默认值
            
        Returns:
            Any: 字段值，如果字段不存在返回默认值
        """
        value = self.client.hget(key, field)
        if value is None:
            return default
        
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    
    def hmset(self, key: str, mapping: Dict[str, Any]) -> bool:
        """
        批量设置哈希字段
        
        Args:
            key: 哈希键名
            mapping: 字段字典
            
        Returns:
            bool: 是否设置成功
        """
        processed_mapping = {}
        for field, value in mapping.items():
            if not isinstance(value, (str, int, float, bytes)):
                value = json.dumps(value)
            processed_mapping[field] = value
        
        return bool(self.client.hmset(key, processed_mapping))
    
    def hmget(self, key: str, fields: List[str]) -> Dict[str, Any]:
        """
        批量获取哈希字段的值
        
        Args:
            key: 哈希键名
            fields: 字段名列表
            
        Returns:
            Dict[str, Any]: 字段名到值的字典，不存在的字段值为 None
        """
        values = self.client.hmget(key, fields)
        result = {}
        
        for field, value in zip(fields, values):
            if value is None:
                result[field] = None
            else:
                try:
                    result[field] = json.loads(value)
                except (json.JSONDecodeError, TypeError):
                    result[field] = value
        
        return result
    
    def hgetall(self, key: str) -> Dict[str, Any]:
        """
        获取哈希的所有字段和值
        
        Args:
            key: 哈希键名
            
        Returns:
            Dict[str, Any]: 字段字典
        """
        data = self.client.hgetall(key)
        result = {}
        
        for field, value in data.items():
            try:
                result[field] = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                result[field] = value
        
        return result
    
    def hdel(self, key: str, *fields: str) -> int:
        """
        删除一个或多个哈希字段
        
        Args:
            key: 哈希键名
            *fields: 要删除的字段名
            
        Returns:
            int: 成功删除的字段数量
        """
        return self.client.hdel(key, *fields)
    
    def hexists(self, key: str, field: str) -> bool:
        """
        检查哈希字段是否存在
        
        Args:
            key: 哈希键名
            field: 字段名
            
        Returns:
            bool: 是否存在
        """
        return bool(self.client.hexists(key, field))
    
    def hkeys(self, key: str) -> List[str]:
        """
        获取哈希的所有字段名
        
        Args:
            key: 哈希键名
            
        Returns:
            List[str]: 字段名列表
        """
        return self.client.hkeys(key)
    
    def hvals(self, key: str) -> List[Any]:
        """
        获取哈希的所有字段值
        
        Args:
            key: 哈希键名
            
        Returns:
            List[Any]: 字段值列表
        """
        values = self.client.hvals(key)
        result = []
        
        for value in values:
            try:
                result.append(json.loads(value))
            except (json.JSONDecodeError, TypeError):
                result.append(value)
        
        return result
    
    def hlen(self, key: str) -> int:
        """
        获取哈希的字段数量
        
        Args:
            key: 哈希键名
            
        Returns:
            int: 字段数量
        """
        return self.client.hlen(key)
    
    def hincrby(self, key: str, field: str, amount: int = 1) -> int:
        """
        将哈希字段的值增加指定的整数
        
        Args:
            key: 哈希键名
            field: 字段名
            amount: 增加的数量
            
        Returns:
            int: 增加后的值
        """
        return self.client.hincrby(key, field, amount)
    
    # ==================== 列表操作 ====================
    
    def lpush(self, key: str, *values: Any) -> int:
        """
        从左侧插入一个或多个值到列表
        
        Args:
            key: 列表键名
            *values: 要插入的值
            
        Returns:
            int: 插入后列表的长度
        """
        processed_values = []
        for v in values:
            if not isinstance(v, (str, int, float, bytes)):
                v = json.dumps(v)
            processed_values.append(v)
        
        return self.client.lpush(key, *processed_values)
    
    def rpush(self, key: str, *values: Any) -> int:
        """
        从右侧插入一个或多个值到列表
        
        Args:
            key: 列表键名
            *values: 要插入的值
            
        Returns:
            int: 插入后列表的长度
        """
        processed_values = []
        for v in values:
            if not isinstance(v, (str, int, float, bytes)):
                v = json.dumps(v)
            processed_values.append(v)
        
        return self.client.rpush(key, *processed_values)
    
    def lpop(self, key: str, count: int = 1) -> Union[Any, List[Any]]:
        """
        从左侧弹出一个或多个值
        
        Args:
            key: 列表键名
            count: 弹出的数量
            
        Returns:
            Union[Any, List[Any]]: 弹出的值，如果列表为空返回 None
        """
        if count == 1:
            value = self.client.lpop(key)
            if value is None:
                return None
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        else:
            values = self.client.lpop(key, count)
            if values is None:
                return []
            
            result = []
            for v in values:
                try:
                    result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.append(v)
            return result
    
    def rpop(self, key: str, count: int = 1) -> Union[Any, List[Any]]:
        """
        从右侧弹出一个或多个值
        
        Args:
            key: 列表键名
            count: 弹出的数量
            
        Returns:
            Union[Any, List[Any]]: 弹出的值，如果列表为空返回 None
        """
        if count == 1:
            value = self.client.rpop(key)
            if value is None:
                return None
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        else:
            values = self.client.rpop(key, count)
            if values is None:
                return []
            
            result = []
            for v in values:
                try:
                    result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.append(v)
            return result
    
    def lrange(self, key: str, start: int = 0, end: int = -1) -> List[Any]:
        """
        获取列表指定范围内的元素
        
        Args:
            key: 列表键名
            start: 起始索引
            end: 结束索引
            
        Returns:
            List[Any]: 元素列表
        """
        values = self.client.lrange(key, start, end)
        
        result = []
        for v in values:
            try:
                result.append(json.loads(v))
            except (json.JSONDecodeError, TypeError):
                result.append(v)
        
        return result
    
    def llen(self, key: str) -> int:
        """
        获取列表长度
        
        Args:
            key: 列表键名
            
        Returns:
            int: 列表长度
        """
        return self.client.llen(key)
    
    def lindex(self, key: str, index: int) -> Any:
        """
        根据索引获取列表元素
        
        Args:
            key: 列表键名
            index: 索引
            
        Returns:
            Any: 索引处的元素，如果索引越界返回 None
        """
        value = self.client.lindex(key, index)
        if value is None:
            return None
        
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value
    
    def lset(self, key: str, index: int, value: Any) -> bool:
        """
        设置列表指定索引的元素值
        
        Args:
            key: 列表键名
            index: 索引
            value: 新值
            
        Returns:
            bool: 是否设置成功
        """
        if not isinstance(value, (str, int, float, bytes)):
            value = json.dumps(value)
        
        return bool(self.client.lset(key, index, value))
    
    def ltrim(self, key: str, start: int, end: int) -> bool:
        """
        修剪列表，只保留指定范围内的元素
        
        Args:
            key: 列表键名
            start: 起始索引
            end: 结束索引
            
        Returns:
            bool: 是否修剪成功
        """
        return bool(self.client.ltrim(key, start, end))
    
    def lrem(self, key: str, count: int, value: Any) -> int:
        """
        从列表中删除指定值的元素
        
        Args:
            key: 列表键名
            count: 删除数量（0表示删除所有，正数从左侧开始，负数从右侧开始）
            value: 要删除的值
            
        Returns:
            int: 删除的元素数量
        """
        if not isinstance(value, (str, int, float, bytes)):
            value = json.dumps(value)
        
        return self.client.lrem(key, count, value)
    
    # ==================== 集合操作 ====================
    
    def sadd(self, key: str, *values: Any) -> int:
        """
        向集合添加一个或多个成员
        
        Args:
            key: 集合键名
            *values: 要添加的成员
            
        Returns:
            int: 成功添加的成员数量
        """
        processed_values = []
        for v in values:
            if not isinstance(v, (str, int, float, bytes)):
                v = json.dumps(v)
            processed_values.append(v)
        
        return self.client.sadd(key, *processed_values)
    
    def srem(self, key: str, *values: Any) -> int:
        """
        从集合中移除一个或多个成员
        
        Args:
            key: 集合键名
            *values: 要移除的成员
            
        Returns:
            int: 成功移除的成员数量
        """
        processed_values = []
        for v in values:
            if not isinstance(v, (str, int, float, bytes)):
                v = json.dumps(v)
            processed_values.append(v)
        
        return self.client.srem(key, *processed_values)
    
    def smembers(self, key: str) -> Set[Any]:
        """
        获取集合的所有成员
        
        Args:
            key: 集合键名
            
        Returns:
            Set[Any]: 成员集合
        """
        values = self.client.smembers(key)
        
        result = set()
        for v in values:
            try:
                result.add(json.loads(v))
            except (json.JSONDecodeError, TypeError):
                result.add(v)
        
        return result
    
    def sismember(self, key: str, value: Any) -> bool:
        """
        判断成员是否在集合中
        
        Args:
            key: 集合键名
            value: 要判断的成员
            
        Returns:
            bool: 是否在集合中
        """
        if not isinstance(value, (str, int, float, bytes)):
            value = json.dumps(value)
        
        return bool(self.client.sismember(key, value))
    
    def scard(self, key: str) -> int:
        """
        获取集合的成员数量
        
        Args:
            key: 集合键名
            
        Returns:
            int: 成员数量
        """
        return self.client.scard(key)
    
    def spop(self, key: str, count: int = 1) -> Union[Any, Set[Any]]:
        """
        随机移除并返回集合中的一个或多个成员
        
        Args:
            key: 集合键名
            count: 移除数量
            
        Returns:
            Union[Any, Set[Any]]: 移除的成员
        """
        if count == 1:
            value = self.client.spop(key)
            if value is None:
                return None
            
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        else:
            values = self.client.spop(key, count)
            if not values:
                return set()
            
            result = set()
            for v in values:
                try:
                    result.add(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.add(v)
            return result
    
    def sinter(self, *keys: str) -> Set[Any]:
        """
        获取多个集合的交集
        
        Args:
            *keys: 集合键名
            
        Returns:
            Set[Any]: 交集结果
        """
        values = self.client.sinter(*keys)
        
        result = set()
        for v in values:
            try:
                result.add(json.loads(v))
            except (json.JSONDecodeError, TypeError):
                result.add(v)
        
        return result
    
    def sunion(self, *keys: str) -> Set[Any]:
        """
        获取多个集合的并集
        
        Args:
            *keys: 集合键名
            
        Returns:
            Set[Any]: 并集结果
        """
        values = self.client.sunion(*keys)
        
        result = set()
        for v in values:
            try:
                result.add(json.loads(v))
            except (json.JSONDecodeError, TypeError):
                result.add(v)
        
        return result
    
    def sdiff(self, *keys: str) -> Set[Any]:
        """
        获取多个集合的差集
        
        Args:
            *keys: 集合键名
            
        Returns:
            Set[Any]: 差集结果
        """
        values = self.client.sdiff(*keys)
        
        result = set()
        for v in values:
            try:
                result.add(json.loads(v))
            except (json.JSONDecodeError, TypeError):
                result.add(v)
        
        return result
    
    # ==================== 有序集合操作 ====================
    
    def zadd(self, key: str, mapping: Dict[Any, float], nx: bool = False, xx: bool = False) -> int:
        """
        向有序集合添加一个或多个成员
        
        Args:
            key: 有序集合键名
            mapping: 成员到分数的字典
            nx: 仅添加新成员
            xx: 仅更新已存在成员
            
        Returns:
            int: 成功添加的成员数量
        """
        processed_mapping = {}
        for member, score in mapping.items():
            if not isinstance(member, (str, int, float, bytes)):
                member = json.dumps(member)
            processed_mapping[member] = score
        
        return self.client.zadd(key, processed_mapping, nx=nx, xx=xx)
    
    def zrange(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]:
        """
        按索引范围获取有序集合成员
        
        Args:
            key: 有序集合键名
            start: 起始索引
            end: 结束索引
            withscores: 是否返回分数
            
        Returns:
            List[Any]: 成员列表（或成员-分数对列表）
        """
        if withscores:
            result = self.client.zrange(key, start, end, withscores=True)
            processed_result = []
            for member, score in result:
                try:
                    processed_result.append((json.loads(member), score))
                except (json.JSONDecodeError, TypeError):
                    processed_result.append((member, score))
            return processed_result
        else:
            values = self.client.zrange(key, start, end, withscores=False)
            
            result = []
            for v in values:
                try:
                    result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.append(v)
            return result
    
    def zrevrange(self, key: str, start: int = 0, end: int = -1, withscores: bool = False) -> List[Any]:
        """
        按索引范围获取有序集合成员（降序）
        
        Args:
            key: 有序集合键名
            start: 起始索引
            end: 结束索引
            withscores: 是否返回分数
            
        Returns:
            List[Any]: 成员列表（或成员-分数对列表）
        """
        if withscores:
            result = self.client.zrevrange(key, start, end, withscores=True)
            processed_result = []
            for member, score in result:
                try:
                    processed_result.append((json.loads(member), score))
                except (json.JSONDecodeError, TypeError):
                    processed_result.append((member, score))
            return processed_result
        else:
            values = self.client.zrevrange(key, start, end, withscores=False)
            
            result = []
            for v in values:
                try:
                    result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    result.append(v)
            return result
    
    def zrangebyscore(
        self, 
        key: str, 
        min_score: float = float('-inf'), 
        max_score: float = float('inf'), 
        withscores: bool = False,
        offset: int = None,
        num: int = None
    ) -> List[Any]:
        """
        按分数范围获取有序集合成员
        
        Args:
            key: 有序集合键名
            min_score: 最小分数
            max_score: 最大分数
            withscores: 是否返回分数
            offset: 偏移量
            num: 返回数量
            
        Returns:
            List[Any]: 成员列表（或成员-分数对列表）
        """
        if offset is not None and num is not None:
            result = self.client.zrangebyscore(key, min_score, max_score, withscores=withscores, start=offset, num=num)
        else:
            result = self.client.zrangebyscore(key, min_score, max_score, withscores=withscores)
        
        if withscores:
            processed_result = []
            for member, score in result:
                try:
                    processed_result.append((json.loads(member), score))
                except (json.JSONDecodeError, TypeError):
                    processed_result.append((member, score))
            return processed_result
        else:
            processed_result = []
            for v in result:
                try:
                    processed_result.append(json.loads(v))
                except (json.JSONDecodeError, TypeError):
                    processed_result.append(v)
            return processed_result
    
    def zscore(self, key: str, member: Any) -> Optional[float]:
        """
        获取有序集合成员的分数
        
        Args:
            key: 有序集合键名
            member: 成员
            
        Returns:
            Optional[float]: 分数，如果成员不存在返回 None
        """
        if not isinstance(member, (str, int, float, bytes)):
            member = json.dumps(member)
        
        return self.client.zscore(key, member)
    
    def zcard(self, key: str) -> int:
        """
        获取有序集合的成员数量
        
        Args:
            key: 有序集合键名
            
        Returns:
            int: 成员数量
        """
        return self.client.zcard(key)
    
    def zrem(self, key: str, *members: Any) -> int:
        """
        从有序集合中移除一个或多个成员
        
        Args:
            key: 有序集合键名
            *members: 要移除的成员
            
        Returns:
            int: 成功移除的成员数量
        """
        processed_members = []
        for member in members:
            if not isinstance(member, (str, int, float, bytes)):
                member = json.dumps(member)
            processed_members.append(member)
        
        return self.client.zrem(key, *processed_members)
    
    def zincrby(self, key: str, amount: float, member: Any) -> float:
        """
        增加有序集合成员的分数
        
        Args:
            key: 有序集合键名
            amount: 增加的数量
            member: 成员
            
        Returns:
            float: 增加后的分数
        """
        if not isinstance(member, (str, int, float, bytes)):
            member = json.dumps(member)
        
        return self.client.zincrby(key, amount, member)
    
    # ==================== 高级功能 ====================
    
    def pipeline(self):
        """
        创建管道（支持事务）
        
        Returns:
            redis.client.Pipeline: Redis 管道对象
        """
        return self.client.pipeline()
    
    def transaction(self, func, *watches, **kwargs):
        """
        执行事务
        
        Args:
            func: 事务函数
            *watches: 要监视的键
            **kwargs: 其他参数
            
        Returns:
            Any: 事务执行结果
        """
        return self.client.transaction(func, *watches, **kwargs)
    
    def compare_and_set_json(self, key: str, expected: Any, value: Any) -> bool:
        """Compare inside WATCH so a second API worker cannot overwrite an edit."""
        with self.client.pipeline() as pipe:
            try:
                pipe.watch(key)
                current = pipe.get(key)
                if (json.loads(current) if current is not None else None) != expected:
                    return False
                pipe.multi()
                if value is None:
                    pipe.delete(key)
                else:
                    pipe.set(key, json.dumps(value))
                pipe.execute()
                return True
            except redis.WatchError:
                return False

    def lock(self, name: str, timeout: int = None, blocking_timeout: int = None) -> redis.lock.Lock:
        """
        创建分布式锁
        
        Args:
            name: 锁名称
            timeout: 锁超时时间（秒）
            blocking_timeout: 获取锁的最大等待时间（秒）
            
        Returns:
            redis.lock.Lock: 锁对象
        """
        return self.client.lock(name, timeout=timeout, blocking_timeout=blocking_timeout)
    
    def publish(self, channel: str, message: Any) -> int:
        """
        发布消息到频道
        
        Args:
            channel: 频道名称
            message: 消息内容
            
        Returns:
            int: 接收到消息的订阅者数量
        """
        if not isinstance(message, (str, int, float, bytes)):
            message = json.dumps(message)
        
        return self.client.publish(channel, message)
    
    def subscribe(self, *channels: str):
        """
        订阅一个或多个频道
        
        Args:
            *channels: 频道名称
            
        Returns:
            redis.client.PubSub: 订阅对象
        """
        pubsub = self.client.pubsub()
        pubsub.subscribe(*channels)
        return pubsub
    
    # ==================== 实用方法 ====================
    
    def get_or_set(self, key: str, func, ex: int = None) -> Any:
        """
        获取键的值，如果不存在则设置
        
        Args:
            key: 键名
            func: 用于生成值的函数
            ex: 过期时间（秒）
            
        Returns:
            Any: 键对应的值
        """
        value = self.get(key)
        if value is None:
            value = func()
            self.set(key, value, ex=ex)
        
        return value
    
    def cache(self, key: str, ex: int = 3600):
        """
        缓存装饰器
        
        Args:
            key: 缓存键名（可以包含格式化字符串）
            ex: 过期时间（秒）
            
        Returns:
            function: 装饰器函数
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                # 格式化缓存键
                cache_key = key
                if args or kwargs:
                    try:
                        cache_key = key.format(*args, **kwargs)
                    except (IndexError, KeyError):
                        pass
                
                # 尝试从缓存获取
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    return cached_value
                
                # 执行函数并缓存结果
                result = func(*args, **kwargs)
                self.set(cache_key, result, ex=ex)
                return result
            
            return wrapper
        
        return decorator
    
    def rate_limit(self, key: str, limit: int, window: int) -> bool:
        """
        限流器
        
        Args:
            key: 限流键名
            limit: 时间窗口内允许的最大请求数
            window: 时间窗口大小（秒）
            
        Returns:
            bool: 是否允许请求
        """
        current = int(time.time())
        window_start = current - window
        
        # 使用管道确保原子性
        pipe = self.pipeline()
        
        # 移除时间窗口之前的记录
        pipe.zremrangebyscore(key, 0, window_start)
        
        # 获取当前请求数
        pipe.zcard(key)
        
        # 如果未超过限制，添加当前请求
        pipe.zadd(key, {current: current})
        
        # 设置过期时间
        pipe.expire(key, window)
        
        results = pipe.execute()
        
        current_count = results[1]
        return current_count < limit
    
def _get_database_client_singleton_lock() -> threading.Lock:
    lock = getattr(builtins, _DATABASE_CLIENT_SINGLETON_LOCK_KEY, None)
    if lock is None:
        lock = threading.Lock()
        setattr(builtins, _DATABASE_CLIENT_SINGLETON_LOCK_KEY, lock)
    return lock


def _create_database_client():
    if g_config.get('database', {}).get('type') == 'sqlite':
        return SQLiteClient(db_path=g_config.get('database', {}).get('sqlite', {}).get('db_path', 'local_db.sqlite'))
    if redis is None:
        logger.warning(
            "Redis import failed (%s). Falling back to SQLiteClient.",
            _REDIS_IMPORT_ERROR,
        )
        return SQLiteClient(db_path=g_config.get('database', {}).get('sqlite', {}).get('db_path', 'local_db.sqlite'))
    return RedisClient(**g_config.get('database', {}).get('redis', {}))


def get_database_client():
    database_client_instance = getattr(builtins, _DATABASE_CLIENT_SINGLETON_KEY, None)
    if database_client_instance is not None:
        return database_client_instance

    singleton_lock = _get_database_client_singleton_lock()
    with singleton_lock:
        database_client_instance = getattr(builtins, _DATABASE_CLIENT_SINGLETON_KEY, None)
        if database_client_instance is None:
            database_client_instance = _create_database_client()
            setattr(builtins, _DATABASE_CLIENT_SINGLETON_KEY, database_client_instance)
        return database_client_instance


database_client = get_database_client()


# 使用示例
if __name__ == "__main__":
    # 创建 Redis 客户端
    
    try:
        # 测试连接
        print(f"Redis连接状态: {'成功' if database_client._test_connection() else '失败'}")
        
        # 字符串操作示例
        database_client.set('name', '张三')
        name = database_client.get('name')
        print(f"姓名: {name}")
        
        # 哈希操作示例
        database_client.hset('user:1001', 'name', '李四')
        database_client.hset('user:1001', 'age', 30)
        user = database_client.hgetall('user:1001')
        print(f"用户信息: {user}")
        
        # 列表操作示例
        database_client.lpush('tasks', '任务1', '任务2')
        tasks = database_client.lrange('tasks', 0, -1)
        print(f"任务列表: {tasks}")
        
        # 集合操作示例
        database_client.sadd('tags', 'Python', 'Redis', 'Database')
        tags = database_client.smembers('tags')
        print(f"标签集合: {tags}")
        
        # 有序集合示例
        database_client.zadd('scores', {'张三': 85, '李四': 92, '王五': 78})
        top_scores = database_client.zrevrange('scores', 0, 1, withscores=True)
        print(f"前两名的分数: {top_scores}")
        
        # 缓存装饰器示例
        @database_client.cache('user:{user_id}', ex=300)
        def get_user_info(user_id):
            print(f"查询数据库获取用户 {user_id} 的信息")
            return {'id': user_id, 'name': f'用户{user_id}', 'age': 20 + int(user_id)}
        
        user1 = get_user_info('1001')
        print(f"用户1信息: {user1}")
        
        # 从缓存获取
        user1_cached = get_user_info('1001')
        print(f"缓存中的用户1信息: {user1_cached}")
        
        # 限流器示例
        for i in range(5):
            allowed = database_client.rate_limit('api:login:127.0.0.1', limit=3, window=60)
            print(f"请求 {i+1}: {'允许' if allowed else '拒绝'}")
        
    finally:
        # 清理测试数据
        database_client.delete('name', 'user:1001', 'tasks', 'tags', 'scores', 'user:1001')
        
        # 关闭连接
        database_client.close()
