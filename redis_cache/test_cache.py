from manager import CacheManager


def main():
    manager = CacheManager()

    print("创建缓存实例 mycache1（最多 3 个条目）")
    cache = manager.create_or_get_instance("mycache1", maxsize=3)

    print("添加缓存：a, b, c")
    cache["a"] = "apple"
    cache["b"] = "banana"
    cache["c"] = "cherry"

    print("缓存内容:", list(cache.items()))

    print("添加一个超限值（d=durian）")
    cache["d"] = "durian"

    print("缓存内容:", list(cache.items()))

    print("读取值：", cache["b"])  # -> banana
    print("键 a 是否存在：", "a" in cache)  # -> False
    print("缓存大小：", len(cache))  # -> 3
    #
    # print("清空缓存")
    # cache.clear()
    # print("缓存大小：", len(cache))  # -> 0

    print("实例列表：", manager.list_instances())

    # print("删除实例 mycache1")
    # manager.delete_instance("mycache1")
    # print("删除后实例列表：", manager.list_instances())


if __name__ == "__main__":
    main()
