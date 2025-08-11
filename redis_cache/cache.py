import json


class RedisCache:
    """
    基于 Redis 的字典式缓存
    支持 LRU 淘汰策略、类字典操作（getitem/setitem/delitem/in/len/clear 等）
    """

    def __init__(self, name, redis_client, maxsize=None):
        """
        :param name: 缓存实例名（用作 key 前缀）
        :param redis_client: Redis 客户端实例
        :param maxsize: 最大缓存条目数（超过后按 LRU 淘汰）
        """
        self.name = name
        self.redis = redis_client
        self.maxsize = maxsize
        # LRU 列表的 Redis key（记录访问顺序）
        self.lru_key = f"{name}:lru"

    def _redis_key(self, key):
        """
        根据缓存键生成 Redis 存储用的完整 key
        """
        return f"{self.name}:data:{key}"

    def __getitem__(self, key):
        """
        获取缓存值
        :param key: 缓存键
        :return: 反序列化后的 Python 对象
        """
        redis_key = self._redis_key(key)
        val = self.redis.get(redis_key)
        if val is None:
            raise KeyError(key)
        self._touch_key(key)  # 更新 LRU 顺序
        return json.loads(val)  # 反序列化

    def __setitem__(self, key, value):
        """
        设置缓存值
        :param key: 缓存键
        :param value: 可 JSON 序列化的 Python 对象
        """
        redis_key = self._redis_key(key)
        self.redis.set(redis_key, json.dumps(value))  # 序列化成字符串
        self._touch_key(key)  # 更新 LRU 顺序
        self._ensure_maxsize()  # 检查并执行 LRU 淘汰

    def __delitem__(self, key):
        """
        删除缓存键
        """
        redis_key = self._redis_key(key)
        self.redis.delete(redis_key)
        # 从 LRU 列表中移除
        self.redis.lrem(self.lru_key, 0, key)

    def __contains__(self, key):
        """
        检查键是否存在
        """
        return self.redis.exists(self._redis_key(key)) == 1

    def __len__(self):
        """
        获取当前缓存条目数（按 LRU 列表长度统计）
        """
        return self.redis.llen(self.lru_key)

    def clear(self):
        """
        清空当前实例的所有缓存数据
        """
        keys = list(self.redis.scan_iter(f"{self.name}:data:*"))
        if keys:
            self.redis.delete(*keys)
        self.redis.delete(self.lru_key)

    def _touch_key(self, key):
        """
        更新 LRU 列表中键的位置（访问后移动到末尾）
        """
        # 移除旧位置
        self.redis.lrem(self.lru_key, 0, key)
        # 追加到末尾
        self.redis.rpush(self.lru_key, key)

    def _ensure_maxsize(self):
        """
        检查是否超过最大容量，超过则执行 LRU 淘汰
        """
        if not self.maxsize or self.maxsize <= 0:
            return
        while self.redis.llen(self.lru_key) > self.maxsize:
            # 从 LRU 列表头部弹出最旧的键
            oldest = self.redis.lpop(self.lru_key)
            if oldest:
                self.redis.delete(self._redis_key(oldest.decode()))

    def keys(self):
        """
        获取缓存键列表（按 LRU 顺序）
        """
        for key in self.redis.lrange(self.lru_key, 0, -1):
            yield key.decode()

    def values(self):
        """
        获取缓存值列表（按 LRU 顺序）
        """
        for key in self.keys():
            yield self[key]

    def items(self):
        """
        获取缓存键值对（按 LRU 顺序）
        """
        for key in self.keys():
            yield (key, self[key])
