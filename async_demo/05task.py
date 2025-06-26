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


def my_callback(tag, future):
    print(type(future))
    print(future.result())
    print("tag：", tag)


async def main1():
    task = asyncio.create_task(greet("xx", 1))
    # partial：偏函数，作用是可以将这个函数提前准备好一些参数
    # task.add_done_callback(partial(my_callback, tag="zhangsan"))
    task.add_done_callback(partial(my_callback, "zhangsan"))
    await task


# cancel 取消任务
async def do_something():
    print("something started")
    await asyncio.sleep(20)


async def main2():
    task = asyncio.create_task(do_something())
    await asyncio.sleep(1)
    task.cancel()
    # 等待一个已经被取消的任务，是会抛出CanceledError异常
    try:
        await task
    except asyncio.CancelledError as e:
        print(e)
        print("是否被取消：", task.cancelled())


if __name__ == '__main__':
    asyncio.run(main2())
