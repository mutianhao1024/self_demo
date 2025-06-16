# 闭包
def outer_function(x):
    def inner_function(y):
        return x + y

    return inner_function


closure_func = outer_function(10)
print(closure_func(5))  # 输出 15

# 以下代码的运行结果
a, b, c, d = 1, 1, 1000, 1000
print(a is b, c is d)


def foo():
    e = 1000
    f = 1000
    print(e is f, e is d)
    g = 1
    print(g is a)
    # print(id(a), id(b), id(c), id(d), id(e), id(f), id(g))


foo()

"""
输出：
True True
True True
True
140736745501480 140736745501480 1981521247120 1981521247120 1981521247120 1981521247120 140736745501480
解释：
Python 中整数对象的缓存机制是解释上述现象的关键：
小整数（-5 到 256）始终被缓存，相同值的变量指向同一个对象
大整数在同一代码块中可能被缓存，不同代码块中可能不被缓存
is操作符返回 True 表示两个变量指向同一个对象，这在小整数情况下总是成立，在大整数情况下取决于解释器优化
这种缓存机制是 Python 解释器的性能优化策略，虽然方便但也可能带来困惑，建议在需要判断值相等时使用==，只有在明确需要判断对象身份时才使用is。
"""

from datetime import datetime
from dateutil.relativedelta import relativedelta

now = datetime.now().replace(day=1)
# now：2025-05-23
start_date = now - relativedelta(months=11)

# 构造过去12个月的月份字符串
month_list = [
    (now - relativedelta(months=i)).strftime("%Y-%m")
    for i in reversed(range(12))
]

print(month_list)
"""
['2024-06', '2024-07', '2024-08', '2024-09', '2024-10', '2024-11', 
'2024-12', '2025-01', '2025-02', '2025-03', '2025-04', '2025-05']
"""

from typing import Any

# 这个 lambda 表达式定义了一个递归函数，用于将任意深度的嵌套列表展平为一维列表。指定[]作为初始值，确保所有操作都是列表拼接。
"""
递归处理：
如果sub是列表（isinstance(sub, list)为True），递归调用flatten(sub)继续展平。
如果sub不是列表，将其包装为单元素列表[sub]（确保所有结果都是列表）。
"""
flatten = lambda target: sum((flatten(sub) if isinstance(sub, list) else [sub] for sub in target), [])

nested_list: list[Any] = [1, [2, [3, 4], [5]], [6, 7], 8, [[[[[[9, 10], 11]]]]]]
print(flatten(nested_list))

# 单行密码生成器
from typing import Callable
from string import ascii_letters, digits, punctuation
from secrets import choice  # 不使用random 确保做成安全的随机选择

pass_gen: Callable[[int], str] = lambda x: ''.join(choice((ascii_letters + digits + punctuation)) for _ in range(x))
print(pass_gen(6))  # F_wR&T
print(pass_gen(10))  # A|}SEYz2IS

# 电子邮件提取器
import re

get_emails: Callable[[str], list[str | None]] = lambda text: re.findall(
    r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Z|a-z]{2,}\b', text)

with open("log.txt", "r") as file:
    text = file.read()
print(get_emails(text))  # ['123@qq.com', 'abc@qq.com', 'qaz@gmail.com', 'edc@163.com']


print(datetime.now())