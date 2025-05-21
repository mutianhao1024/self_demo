# 闭包
def outer_function(x):
    def inner_function(y):
        return x + y

    return inner_function


closure_func = outer_function(10)
print(closure_func(5))  # 输出 15
