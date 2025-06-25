import asyncio

from async_demo.utils import async_timed


async def greet(name, delay):
    await asyncio.sleep(delay)
    return f"Hello, {name}!"


# timeout：python3.11新增
@async_timed
async def main():
    try:
        async with asyncio.timeout(4):
            task1 = asyncio.create_task(greet("Bob", 1), name="task1")
            task2 = asyncio.create_task(greet("Alice", 3), name="task2")

            result1 = await task1
            print(result1)
            result2 = await task2
            print(result2)
    except asyncio.TimeoutError:
        print("超时了！")
        tasks = asyncio.all_tasks()
        print(tasks)


if __name__ == '__main__':
    asyncio.run(main())
