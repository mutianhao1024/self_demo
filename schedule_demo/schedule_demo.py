# 简单示例
# pip install schedule
import schedule
import time
# def job():
#     print("I'm working...")
#
#
# # 每隔1秒执行一次job函数
# schedule.every(1).seconds.do(job)
# # 每隔10分钟执行一次job函数
# schedule.every(10).minutes.do(job)
# # 每小时的整点执行job函数
# schedule.every().hour.do(job)
# # 每天的14:30分执行job函数
# schedule.every().day.at("14:30").do(job)
# # 随机地在每5到10分钟之间选择一个时间点执行job函数
# schedule.every(5).to(10).minutes.do(job)
# # 每周一执行job函数
# schedule.every().monday.do(job)
# # 每周三的13:15分执行job函数
# schedule.every().wednesday.at("13:15").do(job)
# # 每个小时的第17分钟执行job函数
# schedule.every().minute.at(":17").do(job)
# while True:
#     schedule.run_pending()
#     time.sleep(1)


# 装饰器：通过 @repeat() 装饰静态方法
import time
from schedule import every, repeat, run_pending


@repeat(every().second)
def job():
    print('working...')


while True:
    run_pending()
    time.sleep(1)
