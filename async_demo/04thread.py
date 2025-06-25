import asyncio
import time

from async_demo.utils import async_timed


def get_url(url):
    print(f"开始读取{url}")
    # 同步阻塞2s
    time.sleep(2)
    print(f"完成读取{url}")
    return 'success'


async def greet(name, delay):
    await asyncio.sleep(delay)
    return f"Hello, {name}!"

@async_timed
async def main():
    results = await asyncio.gather(
        asyncio.to_thread(get_url, url="https://www.baidu.com"),
        greet("Charlie", 2)
    )

    print(results)


if __name__ == '__main__':
    asyncio.run(main())
