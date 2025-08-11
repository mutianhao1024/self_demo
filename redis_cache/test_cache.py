from manager import CacheManager


def main():
    manager = CacheManager()

    print("创建缓存实例 user_cache（最多 3 个条目）")
    cache = manager.create_or_get_instance("user_cache", maxsize=3)

    # 缓存 dict/json 数据
    user1 = {"id": 1, "name": "Alice", "roles": ["admin", "editor"]}
    user2 = {"id": 2, "name": "Bob", "roles": ["viewer"]}
    user3 = {"id": 3, "name": "Charlie", "roles": ["editor"]}
    user4 = {"id": 4, "name": "David", "roles": ["admin"]}

    cache["user:1"] = user1
    cache["user:2"] = user2
    cache["user:3"] = user3

    print("初始缓存内容:")
    for k, v in cache.items():
        print(k, "=>", v)

    print("\n添加 user:4（超出限制触发 LRU）")
    cache["user:4"] = user4

    print("当前缓存内容:")
    for k, v in cache.items():
        print(k, "=>", v)

    print("\n读取 user:2：", cache["user:2"])
    print("user:1 是否还存在：", "user:1" in cache)  # 应该是 False

    # print("删除缓存实例")
    # manager.delete_instance("mycache1")
    # print("当前缓存实例列表：", manager.list_instances())


if __name__ == "__main__":
    main()
