import asyncio

from async_demo.utils import async_timed


async def greet(name, delay):
    await asyncio.sleep(delay)
    return f"Hello, {name}!"


# 这是同步执行
# @async_timed
# async def main():
#     # 执行两个协程
#     result1 = await greet("xx", 1)
#     print(result1)
#     result2 = await greet("yy", 2)
#     print(result2)

@async_timed
async def main():
    # 执行两个协程，并发执行需要包装为task对象
    task1 = asyncio.create_task(greet("xx", 1))
    task2 = asyncio.create_task(greet("yy", 2))

    # 对创建好的任务进行await
    result1 = await task1
    print(result1)
    result2 = await task2
    print(result2)

    # 错误写法
    # 必须把所有任务都创建好，再分别await，才能并发运行
    # 不能创建完任务直接await，这样会导致同步执行
    # result1 = await asyncio.create_task(greet("xx", 1))
    # result2 = await asyncio.create_task(greet("yy", 2))


# 用TaskGroup方式并发运行 3.11版本新增的功能
# @async_timed
# async def main1():
#     async with asyncio.TaskGroup() as tg:
#         task1 = tg.create_task(greet("xx", 1))
#         task2 = tg.create_task(greet("yy", 2))
#     print(task1.result())
#     print(task2.result())

# gather 方式并发运行
@async_timed
async def main2():
    result = await asyncio.gather(
        greet("xx", 1),
        greet("yy", 3),
        greet("zz", 2),
        return_exceptions=True  # 返回异常，程序不会崩掉
    )
    print(result)


# as_completed：与asyncio.gather()不同的是：asyncio.as_completed()每执行完一个协程就会返回
@async_timed
async def main3():
    aws = [greet("xx", 1), greet("yy", 3), greet("zz", 2)]
    for coro in asyncio.as_completed(aws):
        result = await coro
        print(result)


if __name__ == '__main__':
    asyncio.run(main3())
