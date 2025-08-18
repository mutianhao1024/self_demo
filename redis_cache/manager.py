import redis

from redis_cache.cache import RedisCache

# 存储所有缓存实例名的 Redis 集合 key
REDIS_INSTANCE_SET_KEY = "cache:instances"
# REDIS_URL="redis://192.168.44.128:6379/0"
REDIS_URL="redis://localhost:6379/0"


class CacheManager:
    """
    缓存实例管理器
    用于统一管理多个 RedisDictCache 实例（即不同命名空间的缓存）
    """

    def __init__(self, redis_url=REDIS_URL):
        # 创建 Redis 客户端
        self.redis = redis.from_url(redis_url)
        # 本地实例缓存（避免重复创建）
        self.instances = {}

    def create_or_get_instance(self, name, maxsize=None):
        """
        创建新的缓存实例，或者获取已有实例
        :param name: 缓存实例名称（会作为 Redis key 前缀）
        :param maxsize: 最大缓存条目数（超过后按 LRU 淘汰）
        :return: RedisDictCache 实例
        """
        # 判断 Redis 中是否已存在该实例记录
        if self.redis.sismember(REDIS_INSTANCE_SET_KEY, name):
            print(f"⚠️ 实例 {name} 已存在，使用已有实例")
            # 如果本地已缓存该实例，直接返回
            if name in self.instances:
                return self.instances[name]
            else:
                # Redis 里有记录，但本地没有，需要重新构建实例对象
                instance = RedisCache(name, self.redis, maxsize)
                self.instances[name] = instance
                return instance
        else:
            print(f"✅ 创建新实例 {name}")
            # 把实例名加入 Redis 集合
            self.redis.sadd(REDIS_INSTANCE_SET_KEY, name)
            instance = RedisCache(name, self.redis, maxsize)
            self.instances[name] = instance
            return instance

    def delete_instance(self, name):
        """
        删除指定缓存实例及其数据
        :param name: 缓存实例名称
        """
        # 删除该实例下的所有 Redis key
        keys = list(self.redis.scan_iter(f"{name}:*"))
        if keys:
            self.redis.delete(*keys)
        # 从实例集合中移除记录
        self.redis.srem(REDIS_INSTANCE_SET_KEY, name)
        # 从本地实例缓存中移除
        self.instances.pop(name, None)

    def list_instances(self):
        """
        获取所有缓存实例名
        :return: 列表[str]
        """
        return [i.decode() for i in self.redis.smembers(REDIS_INSTANCE_SET_KEY)]
