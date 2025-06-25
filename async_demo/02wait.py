import asyncio

from async_demo.utils import async_timed


async def greet(name, delay):
    await asyncio.sleep(delay)
    return f"Hello, {name}!"


# 1.wait_for
@async_timed
async def main():
    try:
        # 如果这个协程超时了，那么就没办法继续运行了
        result = await asyncio.wait_for(greet("xx", 2), timeout=1)
        print(result)
    except asyncio.TimeoutError:
        print("超时了！")
        tasks = asyncio.all_tasks()
        print(tasks)


@async_timed
async def main1():
    aws = [
        asyncio.create_task(greet("xx", 1)),
        asyncio.create_task(greet("yy", 3))
    ]
    # wait函数返回的结果是一个元组，元组中的第一个元素是已经完成的任务，第二个元素是未完成的任务
    # 不指定timeout，就不会超时
    done, pending = await asyncio.wait(aws, timeout=2, return_when=asyncio.ALL_COMPLETED)
    print(done)
    print(pending)
    # for task in pending:
    #     result = await task
    #     print(result)


if __name__ == '__main__':
    asyncio.run(main1())
