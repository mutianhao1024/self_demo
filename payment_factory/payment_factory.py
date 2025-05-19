# 工厂类测试
from abc import ABC, abstractmethod


# 定义接口类（基类）
class BasePayment(ABC):
    @abstractmethod
    def pay(self, amount):
        pass


# 定义不同的子类
class Alipay(BasePayment):
    def pay(self, amount):
        print(f"使用支付宝支付{amount}元")


class WeChatPay(BasePayment):
    def pay(self, amount):
        print(f"使用微信支付{amount}元")


class CreditCard(BasePayment):
    def pay(self, amount):
        print(f"使用信用卡支付 {amount} 元")


# 创建工厂类
class PaymentFactory:
    @staticmethod
    def get_payment(method: str) -> BasePayment:
        if method == 'alipay':
            return Alipay()
        elif method == 'wechat':
            return WeChatPay()
        elif method == 'credit':
            return CreditCard()
        else:
            raise ValueError(f"未知的支付方式: {method}")


#  测试调用代码
def test_payment(method: str, amount: float):
    try:
        payment_instance = PaymentFactory.get_payment(method)
        payment_instance.pay(amount)
    except ValueError as e:
        print(e)


# 示例测试
test_payment('alipay', 100)
test_payment('wechat', 50)
test_payment('credit', 200)
test_payment('paypal', 30)  # 会触发异常
