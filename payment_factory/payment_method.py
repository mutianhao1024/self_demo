# 定义不同的子类
from payment_factory.base_payment import BasePayment


class Alipay(BasePayment):
    def pay(self, amount):
        print(f"使用支付宝支付{amount}元")


class WeChatPay(BasePayment):
    def pay(self, amount):
        print(f"使用微信支付{amount}元")


class CreditCard(BasePayment):
    def pay(self, amount):
        print(f"使用信用卡支付 {amount} 元")
