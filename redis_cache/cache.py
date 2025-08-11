import redis
import json


class RedisDictCache:
    def __init__(self, name, redis_client, maxsize=None):
        self.name = name
        self.redis = redis_client
        self.maxsize = maxsize
        self.lru_key = f"{name}:lru"

    def _redis_key(self, key):
        return f"{self.name}:data:{key}"

    def __getitem__(self, key):
        redis_key = self._redis_key(key)
        val = self.redis.get(redis_key)
        if val is None:
            raise KeyError(key)
        self._touch_key(key)
        return json.loads(val)  # ← 反序列化成 dict 或原始类型

    def __setitem__(self, key, value):
        redis_key = self._redis_key(key)
        self.redis.set(redis_key, json.dumps(value))  # ← 序列化成字符串
        self._touch_key(key)
        self._ensure_maxsize()

    def __delitem__(self, key):
        redis_key = self._redis_key(key)
        self.redis.delete(redis_key)
        self.redis.lrem(self.lru_key, 0, key)

    def __contains__(self, key):
        return self.redis.exists(self._redis_key(key)) == 1

    def __len__(self):
        # return len(list(self.redis.scan_iter(f"{self.name}:data:*")))
        return self.redis.llen(self.lru_key)

    def clear(self):
        keys = list(self.redis.scan_iter(f"{self.name}:data:*"))
        if keys:
            self.redis.delete(*keys)
        self.redis.delete(self.lru_key)

    def _touch_key(self, key):
        # 从LRU列表中移除指定的key（0表示移除所有匹配的元素）
        self.redis.lrem(self.lru_key, 0, key)
        # 将key重新添加到LRU列表的末尾
        self.redis.rpush(self.lru_key, key)

    def _ensure_maxsize(self):
        if not self.maxsize or self.maxsize <= 0:
            return
        while self.redis.llen(self.lru_key) > self.maxsize:
            oldest = self.redis.lpop(self.lru_key)
            if oldest:
                self.redis.delete(self._redis_key(oldest.decode()))

    def keys(self):
        for key in self.redis.lrange(self.lru_key, 0, -1):
            yield key.decode()

    def values(self):
        for key in self.keys():
            yield self[key]

    def items(self):
        for key in self.keys():
            yield (key, self[key])
