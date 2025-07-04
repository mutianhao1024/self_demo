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


# 随机打乱列表中的元素，且要求不能使用额外的内存空间 --> 洗牌算法
def shuffle_list1(lst):
    # 对于每个元素 i，随机生成一个索引 j（范围是整个列表）
    for i in range(len(lst)):
        j = random.randint(0, len(lst) - 1)
        # 将 lst[i] 和 lst[j] 交换位置
        lst[i], lst[j] = lst[j], lst[i]
    return lst


my_list = [1, 2, 3, 4, 5]
shuffled_list1 = shuffle_list1(my_list)
print("打乱后的列表1：", shuffled_list1)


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

# 字符串反转
def reverse_string1(s):
    reversed_str = ""
    for char in s:
        reversed_str = char + reversed_str
    return reversed_str


s = 'abcd'
print(reverse_string1(s))  # 输出dcba

# 方法二
print(s[::-1])


# 列表中有 1000000 个元素，取值范围是[1000,10000)，设计一个函数找到列表中的重复元素
# 方法一：
def find_repeat_element(lst):
    seen = set()
    for item in lst:
        if item in seen:
            pass  # 元素已经出现，跳过
        seen.add(item)  # 元素未出现，添加到集合中
    return seen


# 方法二：
def find_repeat_element1(lst):
    from collections import Counter
    counter = Counter(lst)
    # 取出count大于1的元素
    # count_list = []
    # for item, count in counter.items():
    #     if count > 1:
    #         count_list.append(item)
    # return count_list
    count_list = [item for item, count in counter.items() if count > 1]
    return count_list


# 示例调用
nums = [1000, 1001, 1002, 1002, 1003, 1004, 1005, 1005, 1005, 1006] * 100000
print(find_repeat_element(nums))
print(find_repeat_element1(nums))

# 获取一段时间内，每一天的日期
from datetime import datetime, timedelta

start_date = "2024-11-05 00:00:00"
end_date = "2024-12-06 00:00:00"

# 将字符串转换为 datetime 对象
current = datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
end = datetime.strptime(end_date, "%Y-%m-%d %H:%M:%S")

filled_result = []

while current < end:
    date_str = current.date().isoformat()
    filled_result.append({
        "date": date_str,
    })
    current += timedelta(days=1)

# print(filled_result)

# 时间戳转换日期
start_date = 1632796800000
start_dt = datetime.fromtimestamp(start_date / 1000)
print(start_dt)  # 2021-09-28 10:40:00


def multiply():
    return [lambda x: i * x for i in range(4)]


def multiply1():
    return [lambda x, i=i: i * x for i in range(4)]


print([m(100) for m in multiply()])
print([m(100) for m in multiply1()])

print({x for x in 'hello world' if x not in 'abcdefg'})


class Parent:
    x = 1


class Child1(Parent):
    pass


class Child2(Parent):
    pass


print(Parent.x, Child1.x, Child2.x)  # 1 1 1
Child1.x = 2
print(Parent.x, Child1.x, Child2.x)  # 1 2 1
Parent.x = 3
print(Parent.x, Child1.x, Child2.x)  # 3 2 3


class A:
    def who(self):
        print('A', end='')


class B(A):
    def who(self):
        super(B, self).who()
        print('B', end='')


class C(A):
    def who(self):
        super(C, self).who()
        print('C', end='')


class D(B, C):
    def who(self):
        super(D, self).who()
        print('D', end='')


item = D()
item.who()


def extend_list(val, items=[]):
    items.append(val)
    return items


list1 = extend_list(10)
list2 = extend_list(123, [])
list3 = extend_list('a')
print(list1)
print(list2)
print(list3)


class A:
    def __init__(self, value):
        self.__value = value

    @property
    def value(self):
        return self.__value


obj = A(1)
obj.__value = 2
print(obj.value)
print(obj.__value)

import sys

a, b, c, d = 1, 1, 100000, 100000
print(a is b, c is d)


def foo():
    e = 100000
    f = 100000
    print(e is f, e is d)
    g = 1
    print(g is a)

    print(id(a), id(b), id(c), id(d), id(e), id(f), id(g))


foo()
print(sys.version)

url = "/ui/search/general/display"
name = url.split('/')[2:-1]
print(name)  # ['search', 'general']
# [start, end] 不包含下标为end的数据
slice_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
print(slice_list[0:5])  # [1, 2, 3, 4, 5]

import json

content = "{\"data_field\": {\"db_url\": {\"type\": \"string\", \"verbose_name\": {\"zh\": \"数据库连接URL\", \"en\": \"DB url\"}, \"required\": true, \"allow_null\": false}, \"db_driver_class_name\": {\"type\": \"string\", \"verbose_name\": {\"zh\": \"数据库驱动程序类名\", \"en\": \"DB driver class name\"}, \"required\": true, \"allow_null\": false}, \"db_user\": {\"type\": \"string\", \"verbose_name\": {\"zh\": \"账号\", \"en\": \"User\"}, \"required\": true, \"allow_null\": false}, \"db_password\": {\"type\": \"password\", \"verbose_name\": {\"zh\": \"密码\", \"en\": \"Password\"}, \"required\": true, \"allow_null\": false}, \"sql\": {\"type\": \"string\", \"verbose_name\": {\"zh\": \"查询SQL\", \"en\": \"SQL\"}, \"required\": true, \"allow_null\": false}}}"
print(json.loads(content))  # 字符串转换为python字典
