import asyncio
from functools import partial

# 1、exception
async def task_will_fail():
    await asyncio.sleep(1)
    raise Exception("任务失败了")


async def main():
    # create_task创建完任务后，这个任务会立马被加入到事件循环中进行调度了
    task = asyncio.create_task(task_will_fail())
    # 如果任务中没有出现异常，调用exception方法就会出现异常
    # print(task.exception())
    await asyncio.sleep(2)
    print(task.exception())


# 2、add_done_callback
async def greet(name, delay):
    await asyncio.sleep(delay)
    return f"Hello, {name}!"


def my_callback(future):
    print(type(future))
    print(future.result())


async def main1():
    task = asyncio.create_task(greet("xx", 1))
    # partial：偏函数，作用是可以将这个函数提前准备
    task.add_done_callback(my_callback)
    await task


if __name__ == '__main__':
    asyncio.run(main1())
