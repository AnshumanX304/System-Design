from typing import Dict
from ..enums import PaymentMode
from ..strategies.payment_strategy import PaymentStrategy


class PaymentProcessor:
    def __init__(self, strategies: Dict[PaymentMode, PaymentStrategy]):
        self._strategies = strategies
    def make_payment(self, amount: float, payment_mode: PaymentMode) -> bool:
        if payment_mode not in self._strategies:
            raise ValueError(f"Unsupported payment mode: {payment_mode}")
        return self._strategies[payment_mode].make_payment(amount)
