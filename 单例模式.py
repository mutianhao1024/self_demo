import threading
import time


class Singleton:
    instance = None
    lock = threading.RLock()  # 加锁（递归锁）防止并发创建新对象

    def __init__(self, name):
        self.name = name

    def __new__(cls, *args, **kwargs):
        if cls.instance:
            return cls.instance
        # 加锁
        with cls.lock:
            # time.sleep(0.5)
            if cls.instance:
                return cls.instance
            cls.instance = object.__new__(cls)  # 创建空对象
            return cls.instance


# obj1 = Singleton('obj1')
# print(obj1)
# obj2 = Singleton('obj2')
# print(obj2)

def task():
    obj = Singleton('x')
    print(obj)


for i in range(10):
    t = threading.Thread(target=task)
    t.start()

"""
输出：
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>
<__main__.Singleton object at 0x0000024AFD72C090>

"""

# import time
# from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
#
#
# # import nb_log
#
# def f(x):
#     pass
#     if x % 1000 == 0:
#         print(x)
#
#
# if __name__ == '__main__':
#     pool = ProcessPoolExecutor(10)  # 这个分别测试进程池和线程池运行10万次无io 无cpu函数的耗时
#     # pool = ThreadPoolExecutor(10)
#     t1 = time.time()
#     for i in range(100000):
#         pool.submit(f, i)
#     pool.shutdown()
#     print(time.time() - t1)
#
# """
# ProcessPoolExecutor：32.04544425010681
# ThreadPoolExecutor：0.8239986896514893
# """