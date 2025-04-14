from datetime import datetime

import pytz

# tz = pytz.timezone("Asia/Shanghai")
# start_date = 1708444800000
# end_date = 1740240000000
# # 获取默认的开始和结束日期（今天）
# today = datetime.now(tz).date()
# start_date = datetime.fromtimestamp(int(start_date) / 1000, tz).date() if start_date else today
# end_date = datetime.fromtimestamp(int(end_date) / 1000, tz).date() if end_date else today
# time_range = f"{start_date} - {end_date}"
# print(today)
# print(start_date)
# print(end_date)
# print(time_range)


import pycountry

currency_list = []
country_list = []
for currency in pycountry.currencies:
    currency_list.append(currency.alpha_3)
print(currency_list)

for country in pycountry.countries:
    country_list.append(country.alpha_2)
print(country_list)
# from collections import Counter
#
# input_string = "hello"
# result = Counter(input_string)
# print(dict(result))