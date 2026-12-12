# FIX (PEP 8): space after commas and around `:` / `->`, two blank lines between classes.
from abc import ABC, abstractmethod


class PaymentStrategy(ABC):
    @abstractmethod
    def make_payment(self, amount: float) -> bool:
        pass


class CashPayment(PaymentStrategy):
    def make_payment(self, amount: float) -> bool:
        print(f"Payment done via Cash for {amount} Rs.!")
        return True


class CardPayment(PaymentStrategy):
    def make_payment(self, amount: float) -> bool:
        print(f"Payment done via Card for {amount} Rs.!")
        return True
