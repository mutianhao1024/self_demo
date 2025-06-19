"""
测试python内置函数
"""

# 1. abs()：返回一个数字的绝对值。 参数可以是整数、浮点数或任何实现了 __abs__() 的对象。 如果参数是一个复数，则返回它的模。
print(abs(-10))
print(abs(10.5))
print(abs(complex(3, 4)))

# 2. all()：返回一个布尔值，表示给定可迭代对象中的所有元素是否都为真。
print(all([True, True, True]))
print(all([True, False, True]))
print(all([1, 2, 0]))

# 3. any()：返回一个布尔值，表示给定可迭代对象中的至少一个元素是否为真。
print(any([True, False, False]))
print(any([False, False, False]))
print(any([1, 2, 0]))

# 4. ascii()：返回一个字符串，表示给定对象在ASCII编码下的表示形式。
print(ascii('Hello, World!'))
print(ascii("二楼要盖在一楼上"))
print(ascii(complex(3, 4)))  # (3+4j)

# 5. bin()：返回一个字符串，表示给定整数的二进制表示。
print(bin(10))
print(bin(-10))

# 6. bool()：返回一个布尔值，表示给定对象的布尔值。
print(bool(True))
print(bool(False))
print(bool(0))
print(bool(1))
print(bool(0.0))
print(bool(0.1))
print(bool(''))
print(bool('Hello, World!'))

# 7. bytearray()：返回一个字节数组对象，表示给定对象。
print(bytearray(b'Hello, World!'))
print(bytearray('你好!', 'utf-8'))
print(bytearray([72, 101, 108, 108, 111, 44, 32, 87, 111, 114, 108, 100, 33]))

# 8. bytes()：返回一个字节对象，表示给定对象。
print(bytes(b'Hello, World!'))
print(bytes('你好!', 'utf-8'))
print(bytes([72, 101, 108, 108, 111, 44, 32, 87, 111, 114, 108, 100, 33]))

# 9. callable()：返回一个布尔值，表示给定对象是否可调用。
print(callable(print))
print(callable(len))
print(callable(lambda x: x * x))
print(callable('hello'))
print(callable([1, 2, 3]))

# 10. chr()：返回一个字符串，表示给定整数对应的ASCII字符。
print(chr(65))
print(chr(97))

# 11. compile()：返回一个编译后的代码对象，表示给定源代码。
print(compile('print("Hello, World!")', '<string>', 'exec'))
print(compile('print("Hello, World!")', '<string>', 'eval'))
print(compile('print("Hello, World!")', '<string>', 'single'))

# 12. complex()：返回一个复数对象，表示给定实数和虚数部分。
print(complex('+1.23'))
print(complex('-4.5j'))
print(complex('-1.23+4.5j'))
print(complex('\t( -1.23+4.5J )\n'))
print(complex('-Infinity+NaNj'))
print(complex(1.23))
print(complex(imag=-4.5))
print(complex(-1.23, 4.5))


# 13. delattr()：删除对象中的指定属性。
class Person:
    name = 'Alice'
    age = 18
    gender = 'Female'
    height = 170.5


# delattr(Person, 'name')
# print(Person.name) # AttributeError: type object 'Person' has no attribute 'name'

# 14. dir()：返回一个列表，表示给定对象中的属性。
print(dir(Person))

# 15. divmod()：返回一个元组，表示两个数除法后的商和余数。
print(divmod(10, 3))
print(divmod(10.5, 3))

# 16 dict(): 返回一个字典对象，表示给定对象。
print(dict([('name', 'Alice'), ('age', 18), ('gender', 'Female'), ('height', 170.5)]))
print(dict(name='Alice', age=18, gender='Female', height=170.5))

# 17. enumerate()：返回一个枚举对象，表示给定可迭代对象中的元素和索引。
print(list(enumerate(['Alice', 'Bob', 'Charlie'])))  # [(0, 'Alice'), (1, 'Bob'), (2, 'Charlie')]
print(list(enumerate(['Alice', 'Bob', 'Charlie'], start=1)))  # [(1, 'Alice'), (2, 'Bob'), (3, 'Charlie')]

# 18. eval()：返回一个表达式的值，表示给定字符串。此函数可执行任意代码。 调用它时附带用户提供的输入可能导致安全弱点。
print(eval('10.5 + 20.5'))
print(eval('print("Hello, World!")'))
print(eval('lambda x: x * x', {'x': 10}))

# 19. exec()：执行给定字符串中的代码，并返回结果。此函数可执行任意代码。 调用它时附带用户提供的输入可能导致安全弱点。
print(exec('print("Hello, World!")'))
print(exec('x = 10\ny = 20\nprint(x + y)'))

# 20. filter()：返回一个迭代器，表示给定可迭代对象中的元素，满足给定条件。
print(list(filter(lambda x: x % 2 == 0, range(10))))
print(list(filter(lambda x: x % 2 != 0, range(10))))
print(list(filter(lambda x: x > 5, range(10))))

# 21. format()：返回一个字符串，表示给定对象格式化后的结果。
print(format(10.5, '.2f'))
print(format('Hello, World!', '>20'))

# 22. float()：返回一个浮点数对象，表示给定对象。
print(float(10))
print(float(10.5))

# 23. getattr()：返回对象中的指定属性。
print(getattr(Person, 'name'))
print(getattr(Person, 'age'))

# 24. globals()：返回一个字典，表示当前作用域中的全局变量。
print(globals())
print(globals()['__name__'])

# 25. hasattr()：返回一个布尔值，表示对象中是否存在指定属性。
print(hasattr(Person, 'name'))
print(hasattr(Person, 'age'))

# 26. hash()：返回一个整数，表示给定对象的哈希值。
print(hash('Hello, World!'))
print(hash(10))

# 27. help()：返回一个字符串，表示给定对象的帮助信息。
print(help(Person))
print(help(print))

# 28. hex()：返回一个字符串，表示给定整数的十六进制表示。
print(hex(10))
print(hex(-10))

# 29. id()：返回一个整数，表示给定对象的内存地址。
print(id('Hello, World!'))
print(id(10))

# 30. input()：返回用户输入的字符串。
# print(input('请输入：'))

# 31. int()：返回一个整数对象，表示给定对象。
print(int('10'))
print(int('   -12_345\n'))
print(int('FACE', 16))
print(int('0xface', 0))
print(int('01110011', base=2))

# 32. isinstance()：返回一个布尔值，表示给定对象是否是给定类型的实例。
print(isinstance('Hello, World!', str))
print(isinstance(10, int))


# 33. issubclass()：返回一个布尔值，表示给定类是否是给定类的子类。
class Animal:
    pass


class Dog(Animal):
    pass


print(issubclass(Dog, Animal))
print(issubclass(Dog, object))

# 34. iter()：返回一个迭代器对象，表示给定可迭代对象。
print(iter([1, 2, 3]))
print(iter('Hello, World!'))
print(iter({'name': 'Alice', 'age': 18}))

# 35. len()：返回一个整数，表示给定对象的长度。
print(len([1, 2, 3]))
print(len('Hello, World!'))

# 36. locals()：返回一个字典，表示当前作用域中的局部变量。
print(locals())
print(locals()['__name__'])

# 37. map()：返回一个迭代器，表示给定可迭代对象中的元素，经过给定函数处理后的结果。
print(list(map(lambda x: x * x, range(10))))
print(list(map(lambda x: x % 2 == 0, range(10))))
print(list(map(lambda x: x > 5, range(10))))
print(list(map(lambda x: x.upper(), ['hello', 'world'])))

# 38. max()：返回一个对象，表示给定可迭代对象中的最大值。
print(max([1, 2, 3]))
print(max([1, 2, 3], key=lambda x: x % 2))
print(max([1, 2, 3], key=lambda x: -x))

# 39. memoryview()：返回一个内存视图对象，表示给定对象。
print(memoryview(b'Hello, World!'))
print(memoryview(bytearray(b'Hello, World!')))

# 40. min()：返回一个对象，表示给定可迭代对象中的最小值。
print(min([1, 2, 3]))
print(min([1, 2, 3], key=lambda x: x % 2))
print(min([1, 2, 3], key=lambda x: -x))


# 41. next()：返回迭代器中的下一个元素。
class MyIterator:
    def __init__(self):
        self.num = 0

    def __next__(self):
        if self.num < 10:
            self.num += 1
            return self.num
        else:
            raise StopIteration


my_iterator = MyIterator()
print("next")
print(next(my_iterator))
print(next(my_iterator))
print()

# 42. oct()：返回一个字符串，表示给定整数的八进制表示。
print(oct(10))
print(oct(-10))

# 43. open()：返回一个文件对象，表示给定文件。
print(open('log.txt', 'r'))

# 44. ord()：返回一个整数，表示给定字符的ASCII码。
print(ord('A'))
print(ord('a'))

# 45.pow(base, exp, mod=None)
# 返回 base 的 exp 次幂；如果 mod 存在，则返回 base 的 exp 次幂对 mod 取余（比 pow(base, exp) % mod 更高效）。 两参数形式 pow(base, exp) 等价于乘方运算符: base**exp。
print(pow(2, 3))
print(pow(-2, 3))
print(pow(2, 3, mod=3))

# 46. print()：打印给定对象。
print('Hello, World!')


# 47. property()：返回一个属性对象，表示给定属性。
class Parrot:
    def __init__(self):
        self._voltage = 100000

    @property
    def voltage(self):
        """Get the current voltage."""
        return self._voltage


p = Parrot()
print(p.voltage)

# 48. range()：返回一个迭代器，表示从开始到结束的整数序列。
for i in range(3):
    print(i)

# 49. repr()：返回一个字符串，表示给定对象的 repr 表示。
print(repr('Hello, World!'))
print(repr(10))

# 50. reversed()：返回一个迭代器，表示给定可迭代对象中的元素，倒序排列。
for i in reversed(range(3)):
    print(i)
print(list(reversed([1, 2, 3])))

# 51. round()：返回一个浮点数，表示给定对象四舍五入后的结果。
print(round(10.5))
print(round(10.5, 1))

# 52. set()：返回一个集合对象，表示给定对象。
# 从列表创建
my_set = set([1, 2, 3, 3])
print(my_set)  # 输出: {1, 2, 3}（自动去重）

# 从字符串创建
char_set = set("hello")
print(char_set)  # 输出: {'h', 'e', 'l', 'o'}（无序且唯一）

# 从元组创建
tuple_set = set((1, 2, 3))
print(tuple_set)  # 输出: {1, 2, 3}

# 53. setattr()：设置对象中的指定属性。
p = Person()
setattr(p, "name", "Alice")  # 等价于: p.name = "Alice"
setattr(p, "age", 30)  # 等价于: p.age = 30

print(p.name)  # 输出: Alice
print(p.age)  # 输出: 30

# 54. slice()：返回一个切片对象，表示给定对象。
# 创建切片对象：从索引0到5（不包含）
s = slice(5)

my_list = [10, 20, 30, 40, 50, 60, 70]
print(my_list[s])  # 输出: [10, 20, 30, 40, 50]

# 创建切片对象：从索引2到5（不包含）
s = slice(2, 5)

my_list = [10, 20, 30, 40, 50, 60, 70]
print(my_list[s])  # 输出: [30, 40, 50]

# 创建切片对象：从索引0到7（不包含），步长为2
s = slice(0, 7, 2)

my_list = [10, 20, 30, 40, 50, 60, 70]
print(my_list[s])  # 输出: [10, 30, 50, 70]

# 55. sorted()：返回一个排序后的列表，表示给定对象。
print(sorted([3, 1, 2]))
print(sorted([3, 1, 2], reverse=True))

# 56. str()：返回一个字符串，表示给定对象。
print(str(10))
print(str(10.5))

# 57. sum()：返回一个数字，表示给定可迭代对象中的元素之和。
print(sum([1, 2, 3]))
print(sum([1, 2, 3], 10))


# 58. super()：返回一个对象，表示给定类的父类对象。
class Animal:
    def __init__(self, name):
        self.name = name

    def eat(self):
        print(f"{self.name} is eating.")


class Dog(Animal):
    def __init__(self, name):
        super().__init__(name)

    def eat(self):
        super().eat()
        print(f"{self.name} is eating dog food.")


dog = Dog("Buddy")
dog.eat()

# 59. tuple()：返回一个元组对象，表示给定对象。
print(tuple([1, 2, 3]))
print(tuple("Hello, World!"))

# 60. type()：返回一个对象，表示给定对象的类型。
print(type(10))
print(type("Hello, World!"))

# 61. vars()：返回一个字典，表示给定对象的属性。
print(vars(Person))

# 62. zip()：返回一个迭代器，表示给定可迭代对象的组合。
print(list(zip([1, 2, 3], [4, 5, 6])))  # [(1, 4), (2, 5), (3, 6)]
print(list(zip([1, 2, 3], [4, 5, 6], [7, 8, 9])))  # [(1, 4, 7), (2, 5, 8), (3, 6, 9)]
