from abc import ABC, abstractmethod


class BasePayment(ABC):

    @abstractmethod
    def pay(self, amount):
        pass
