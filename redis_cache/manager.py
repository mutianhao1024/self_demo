import redis
from cache import RedisDictCache

REDIS_INSTANCE_SET_KEY = "cache:instances"


class CacheManager:
    def __init__(self, redis_url="redis://localhost:6379/0"):
        self.redis = redis.from_url(redis_url)
        self.instances = {}

    def create_or_get_instance(self, name, maxsize=None):
        if self.redis.sismember(REDIS_INSTANCE_SET_KEY, name):
            print(f"⚠️ 实例 {name} 已存在，使用已有实例")
            if name in self.instances:
                return self.instances[name]
            else:
                instance = RedisDictCache(name, self.redis, maxsize)
                self.instances[name] = instance
                return instance
        else:
            print(f"✅ 创建新实例 {name}")
            self.redis.sadd(REDIS_INSTANCE_SET_KEY, name)
            instance = RedisDictCache(name, self.redis, maxsize)
            self.instances[name] = instance
            return instance

    def delete_instance(self, name):
        keys = list(self.redis.scan_iter(f"{name}:*"))
        if keys:
            self.redis.delete(*keys)
        self.redis.srem(REDIS_INSTANCE_SET_KEY, name)
        self.instances.pop(name, None)

    def list_instances(self):
        return [i.decode() for i in self.redis.smembers(REDIS_INSTANCE_SET_KEY)]
