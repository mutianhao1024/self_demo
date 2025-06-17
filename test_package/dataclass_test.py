import dataclasses

"""
Python 中的 @dataclasses.dataclass 装饰器是一个用于快速创建数据类（data class）的工具，
它能自动生成许多样板代码。以下是它的核心功能和特性：
    1. 自动生成基础方法
        会自动生成：
        __init__()：构造函数
        __repr__()：可读的字符串表示
        __eq__()：基于字段值的相等性比较
    可以阅读文档：https://www.cnblogs.com/wang_yb/p/18077397
    
在 Python 中，__post_init__ 是一个特殊方法，
主要用于在 dataclass 或普通类的 __init__ 方法执行后自动执行额外的初始化逻辑。
它是 Python 3.7 引入的 dataclass 装饰器的一部分，但也可以在普通类中手动实现。
"""


@dataclasses.dataclass
class Person:
    name: str
    age: int
    is_adult: bool = dataclasses.field(init=False)  # 标记为不通过构造函数初始化

    def __post_init__(self):
        # 自动计算is_adult属性
        self.is_adult = self.age >= 18
        # 验证年龄范围
        if self.age < 0:
            raise ValueError("年龄不能为负数")


# 使用示例
p = Person("Alice", 30)
print(p)  # Person(name='Alice', age=30, is_adult=True)
print(p.is_adult)  # True


@dataclasses.dataclass
class Student(Person):
    student_id: str

    def __post_init__(self):
        super().__post_init__()
        # 校验学号格式
        if not self.student_id.startswith("S"):
            raise ValueError("学号必须以S开头")


s = Student("Bob", 16, "S123")
print(s)  # Student(name='Bob', age=16, is_adult=False, student_id='S123')
