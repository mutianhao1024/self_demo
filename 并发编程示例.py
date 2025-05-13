import concurrent.futures
import time


# 一个耗时的计算
def count(number):
    for i in range(0, 10000000):
        i = i + 1
    return i * number


if __name__ == "__main__":
    number_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    # 顺序执行
    start_time = time.time()
    for item in number_list:
        print(count(item))
    # Sequential execution in 2.0919599533081055 seconds
    print("Sequential execution in " + str(time.time() - start_time), "seconds")

    # 线程池
    start_time_1 = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(count, item) for item in number_list]
        for futures in concurrent.futures.as_completed(futures):
            print(futures.result())
    # ThreadPoolExecutor execution in 2.1207659244537354 seconds
    print("ThreadPoolExecutor execution in " + str(time.time() - start_time_1), "seconds")

    # 进程池
    start_time_2 = time.time()
    with concurrent.futures.ProcessPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(count, item) for item in number_list]
        for futures in concurrent.futures.as_completed(futures):
            print(futures.result())
    # ProcessPoolExecutor execution in 1.1964688301086426 seconds
    print("ProcessPoolExecutor execution in " + str(time.time() - start_time_2), "seconds")
