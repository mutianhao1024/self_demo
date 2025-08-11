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

    cache["Alice"] = user1
    cache["Bob"] = user2
    cache["Charlie"] = user3

    print("初始缓存内容:")
    for k, v in cache.items():
        print(k, "=>", v)

    print("\n添加 David（超出限制触发 LRU）")
    cache["David"] = user4

    print("当前缓存内容:")
    for k, v in cache.items():
        print(k, "=>", v)

    print("\n读取 Bob：", cache["Bob"])
    print("Alice 是否还存在：", "Alice" in cache)  # False

    print(f"user_cache缓存长度：{len(cache)}")

    print("Bob是否在user_cache中：", "Bob" in cache)

    # # clear()缓存数据
    # print("user_cache缓存内容")
    # for k, v in cache.items():
    #     print(k, "=>", v)
    # cache.clear()
    # print("user_cache缓存已清空")
    # print("user_cache缓存内容")
    # for k, v in cache.items():
    #     print(k, "=>", v)

    # # 查看缓存内容
    # print("缓存的键：")
    # for key in cache.keys():
    #     print(key)
    # print("缓存的值：")
    # for value in cache.values():
    #     print(value)

    # # 删除指定缓存内容
    # del cache["Bob"]
    # print("删除Bob后缓存内容")
    # for k, v in cache.items():
    #     print(k, "=>", v)

    # # 删除实例
    # manager.delete_instance("mycache")
    # print("当前缓存实例列表：", manager.list_instances())


if __name__ == "__main__":
    main()
