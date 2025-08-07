# utf8 中文编码和接码
# 中文文本 → UTF-8 字节流
from urllib.parse import unquote

chinese_text = "你好，世界！"
utf8_bytes = chinese_text.encode('utf-8')  # 编码
print(utf8_bytes)  # b'\xe4\xbd\xa0\xe5\xa5\xbd\xef\xbc\x8c\xe4\xb8\x96\xe7\x95\x8c\xef\xbc\x81'

# UTF-8 字节流 → 中文文本
bytes_data = b'\xe4\xbd\xa0\xe5\xa5\xbd\xef\xbc\x8c\xe4\xb8\x96\xe7\x95\x8c\xef\xbc\x81'
decoded_text = bytes_data.decode('utf-8')  # 解码
print(decoded_text)  # 输出：你好，世界！


encoded_str = "%25E6%259C%25AC%25E7%25B3%25BB%25E7%25BB%259F%25E4%25B8%25AD%25E6%2589%25BE%25E4%25B8%258D%25E5%2588%25B0%25E6%2582%25A8%25E7%259A%2584%25E8%25B4%25A6%25E5%258F%25B7%25E4%25BF%25A1%25E6%2581%25AF%25E3%2580%2582"

# 第一次解码：将 %25 还原为 %
first_decode = unquote(encoded_str)
print("第一次解码:", first_decode)
# 输出: %E6%9C%AC%E7%B3%BB%E7%BB%9F%E4%B8%AD%E6%89%BE%E4%B8%8D%E5%88%B0%E6%82%A8%E7%9A%84%E8%B4%A6%E5%8F%B7%E4%BF%A1%E6%81%AF%E3%80%82

# 第二次解码：还原为中文
final_text = unquote(first_decode)
print("最终解码:", final_text)
# 输出: 本系统中找不到您的账号信息。