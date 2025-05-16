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

from dns.resolver import NoMetaqueries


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


# test_time_decorator()


# 字典提高键值从大到小排序
prices = {
    'AAPL': 191.88,
    'GOOG': 1186.96,
    'IBM': 149.24,
    'ORCL': 48.44,
    'ACN': 166.89,
    'FB': 208.09,
    'SYMC': 21.29
}

# key=lambda x: prices[x] / key=prices.get 都是获取键对应的值
# reverse=True：降序排列（从大到小）
sorted_dict = sorted(prices, key=lambda x: prices[x], reverse=True)
sorted_dict1 = sorted(prices, key=prices.get, reverse=True)
print(sorted_dict)
print(sorted_dict1)


# 写一个函数，传入一个若干个整数的列表，该列表中某个元素出现的次数超过了50%，返回该元素
def find_majority_element(nums):
    # 摩尔投票法
    # 第一步，寻找候选者
    candidate = None
    count = 0
    for target_num in nums:
        if count == 0:
            candidate = target_num
        if target_num == candidate:
            count += 1
        else:
            count -= 1

    # 第二步：验证候选者
    if nums.count(candidate) > len(nums) / 2:
        return candidate
    else:
        return None


print(find_majority_element([1, 2, 2, 2, 3, 4, 2]))


# 写一个函数，传入的参数是一个列表（列表中的元素可能也是一个列表），返回该列表的最大的嵌套深度。例如：列表[1,2,3]的嵌套深度为1，
# 列表[[1],[2,[3]]]的嵌套深度为3
def find_list_depth(lst):
    if not isinstance(lst, list):
        return 0  # 非列表元素，深度为0

    if not lst:  # 空列表，深度为1
        return 1

    max_depth = 1  # 列表本身至少深度为1
    for item in lst:
        item_depth = find_list_depth(item)
        if item_depth + 1 > max_depth:
            max_depth = item_depth + 1
    return max_depth


print(find_list_depth([[1], [2, [3]]]))

"""
有一个通过网络获取数据的函数（可能会因为网络原因出现异常），写一个装饰器让这个函数再出现指定异常时可以重试指定的次数，并在每次重试之前
随机延迟一段时间，最长延迟时间可以通过参数进行控制
"""
import random
import time


def retry_decorator(max_retries=3, max_delay=1.0, exceptions_to_check=Exception):
    """
    装饰器，用于处理函数异常并重试
    :param max_retries: 最大重试次数
    :param max_delay: 最大延迟时间
    :param exceptions_to_check: 默认处理异常为Exception
    :return:
    """

    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions_to_check as e:
                    delay = random.uniform(0, max_delay)
                    time.sleep(delay)
                    print(f"重试中...{e}")
            raise Exception("重试次数已达上限")

        return wrapper

    return decorator


@retry_decorator(max_retries=3, max_delay=1.0)
def get_data():
    """
    模拟获取数据的函数
    :return:
    """
    raise Exception("网络异常")


# get_data()


def reverse_string1(s):
    reversed_str = ""
    for char in s:
        reversed_str = char + reversed_str
    return reversed_str


s = 'abcd'
print(reverse_string1(s))  # 输出dcba

print(s[::-1])
