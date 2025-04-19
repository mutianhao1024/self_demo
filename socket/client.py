# 导入 socket、sys 模块
import socket
import sys

# 创建 socket 对象
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# 获取本地主机名
host = socket.gethostname()

# 设置端口号
port = 9999

# 连接服务，指定主机和端口
s.connect((host, port))

# 接收小于 1024 字节的数据
msg = s.recv(1024)

s.close()

print (msg.decode('utf-8'))


"""
现在我们打开两个终端，第一个终端执行 server.py 文件：

$ python server.py
第二个终端执行 client.py 文件：

$ python client.py 
欢迎访问菜鸟教程！
这时我们再打开第一个终端，就会看到有以下信息输出：

连接地址: ('198.18.1.237', 49968)
"""