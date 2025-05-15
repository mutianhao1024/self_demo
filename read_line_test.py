# # 使用 read() 方法
# with open('log.txt', 'r') as file:
#     content = file.read()
#     print(content)
#     print("********************************")
#
# # 使用 readline() 方法
# with open('log.txt', 'r') as file:
#     while True:
#         line = file.readline()
#         if not line:
#             break
#         print(line.strip())
#     print("********************************")
#
# # 使用 readlines() 方法
# with open('log.txt', 'r') as file:
#     lines = file.readlines()
#     for line in lines:
#         print(line.strip())
import string
from collections import Counter

from numpy.f2py.crackfortran import endifs


######################
# 装饰器测试
# 基本装饰器
# def count_decorator(func):
#     def wrapper(*args, **kwargs):
#         print("开始进行计算")
#         result = func(*args, **kwargs)
#         print("计算结束")
#         return result
#
#     return wrapper
#
#
# # 带参装饰器
# def repeat(num):
#     def count_decorator1(func):
#         def wrapper(*args, **kwargs):
#             print("开始进行计算")
#             for i in range(num):
#                 func(*args, **kwargs)
#             print("计算结束")
#
#         return wrapper
#
#     return count_decorator1
#
#
# @count_decorator
# def count_num(a, b):
#     print(a + b)
#
#
# @repeat(3)
# def count_num1(a, b):
#     print(a + b)
#
#
# count_num(1, 2)
#
# count_num1(1, 2)

# 计算文件中大写字母数
def count_upper(file_path):
    count = 0
    try:
        with open(file_path, "r") as file:
            content = file.read()
            for i in content:
                if i.isupper():
                    count += 1
            return count
    except FileNotFoundError:
        print("文件不存在")


upper_count = count_upper("log.txt")
print("大写字母数：", upper_count)

# 随机打乱列表的元素
import random


def shuffle_list(lst):
    random.shuffle(lst)
    return lst


my_list = [1, 2, 3, 4, 5]
shuffled_list = shuffle_list(my_list)
print("打乱后的列表：", shuffled_list)


# 查找文本文件中最长的单词
def find_longest_word(file_path):
    longest_word = ""
    try:
        with open(file_path, "r") as file:
            for line in file:
                words = line.split()
                for word in words:
                    if len(word) > len(longest_word):
                        longest_word = word
            return longest_word
    except FileNotFoundError:
        print("文件不存在")


longest_word = find_longest_word("log.txt")
print("最长单词：", longest_word)


# 检查是否是回文
def is_palindrome(string):
    return string == string[::-1]


print("是否是回文：", is_palindrome("racecar"))
print("是否是回文：", is_palindrome([1, 2, 2, 1]))
print("是否是回文：", is_palindrome("hello"))


# 打印斐波那契数列前十项
def print_fibo(n):
    fibo = [0, 1]
    for i in range(2, n):
        next_value = fibo[-1] + fibo[-2]
        fibo.append(next_value)
    return fibo


print(print_fibo(10))


def count_word_frequency(file_path):
    # 打开文件并读取内容
    with open(file_path, "r") as file:
        content = file.read()

    # 移除标点符号，并转换为小写
    content = content.translate(str.maketrans("", "", string.punctuation))

    # 分词
    words = content.split()

    from collections import Counter
    # 统计词频
    words_counts = Counter(words)
    # 输出结果
    for word, count in words_counts.items():
        print(f"{word}: {count}")


# 调用函数进行测试
count_word_frequency('log.txt')


# 查询指定序列的所有质数
def find_primes(sequence):
    primes = []
    for num in sequence:
        if num > 1:
            is_prime = True
            for i in range(2, int(num ** 0.5) + 1):
                if num % i == 0:
                    is_prime = False
                    break
            if is_prime:
                primes.append(num)
    return primes


print(find_primes([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))


# 判断数字是否是 armstrong 数
def is_armstrong(number):
    num_str = str(number)
    num_len = len(num_str)
    return sum([int(i) ** num_len for i in num_str]) == number


num = 153
result = is_armstrong(num)
print(result)

# 一行代码，从给定列表中查找出所有的奇数和偶数
giving_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
even_list = [i for i in giving_list if i % 2 == 0]
odd_list = [i for i in giving_list if i % 2 != 0]
print(even_list)
print(odd_list)


# 删除列表重复的元素，要求元素位置先相对保持不变
def remove_data(lst):
    seen = set()
    result_list = []
    for item in lst:
        if item not in seen:
            result_list.append(item)
            seen.add(item)
    return result_list


print(remove_data([1, 2, 2, 4, 3, 4, 4, 5]))
list1 = [1, 2, 2, 4, 3, 4, 4, 5]
result12 = list(set(list1))
print(result12)


# 统计列表中每个数据出现的次数，返回一个字典
def count_data(lst):
    # count_dict = {}
    # for item in lst:
    #     if item in count_dict:
    #         count_dict[item] += 1
    #     else:
    #         count_dict[item] = 1
    # return count_dict
    return dict(Counter(lst))


print(count_data([1, 2, 2, 4, 3, 4, 4, 5]))

# 遍历一个文件夹
import os


def traverse_folder(folder_path):
    for top, dirs, files in os.walk(folder_path):
        print("当前目录：", top)
        print("子目录：", dirs)
        print("文件：", files)


# folder_path = "D:\workspace\demo"
# traverse_folder(folder_path)

# 判断今天是当年第几天
from datetime import datetime


def get_day_of_year(date_str):
    # 将字符串转换为时间对象
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    # 获取该日期是这一年第几天
    day_of_year = date_obj.timetuple().tm_yday
    return day_of_year


date_input = "2025-05-04"
day_of_year_result = get_day_of_year(date_input)
print(f"{date_input} 是这一年中的第 {day_of_year_result} 天")


def day_of_year(year, month, day):
    import datetime
    # 创建所给日期的对象
    date = datetime.date(year, month, day)
    # 创建同年1月1日的对象
    date_start = datetime.date(year, 1, 1)
    return (date - date_start).days + 1


print(day_of_year(2025, 5, 4))


# 记录函数执行时间的装饰器
def time_decorator(func):
    import time
    """
    记录函数执行时间的装饰器
    """

    def wrapper(*args, **kwargs):
        start_time = time.time()
        result11 = func(*args, **kwargs)
        end_time = time.time()
        total_time = end_time - start_time
        print(f"{func.__name__} 函数执行时间：{total_time} 秒")
        return result11

    return wrapper


@time_decorator
def test_time_decorator():
    import time
    time.sleep(2)
    print("test_time_decorator")


test_time_decorator()
