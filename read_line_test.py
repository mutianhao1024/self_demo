# 使用 read() 方法
with open('log.txt', 'r') as file:
    content = file.read()
    print(content)
    print("********************************")

# 使用 readline() 方法
with open('log.txt', 'r') as file:
    while True:
        line = file.readline()
        if not line:
            break
        print(line.strip())
    print("********************************")

# 使用 readlines() 方法
with open('log.txt', 'r') as file:
    lines = file.readlines()
    for line in lines:
        print(line.strip())


######################
# 装饰器测试

def count_decorator(func):
    def wrapper(*args, **kwargs):
        print("开始进行计算")
        result = func(*args, **kwargs)
        print("计算结束")
        return result

    return wrapper


@count_decorator
def count_num(a, b):
    print(a + b)

count_num(1, 2)