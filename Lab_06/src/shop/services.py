"""Business services for discounts and checkout."""

import os

from .models import Cart
from .protocols import Notifier, PaymentGateway
from .value_objects import Money


class PaymentError(Exception):
    """Raised when the payment provider cannot complete a payment."""


class PercentageDiscount:
    def __init__(self, percent: float) -> None:
        if not 0 <= percent <= 100:
            raise ValueError("Invalid discount: percent must be between 0 and 100")
        self.percent = percent

    def apply(self, total: Money) -> Money:
        return Money(total.amount * (1 - self.percent / 100), total.currency)


class CheckoutService:
    def __init__(self, payment_gateway: PaymentGateway, notifier: Notifier) -> None:
        self._gateway = payment_gateway
        self._notifier = notifier

    def checkout(self, email: str, cart: Cart) -> str:
        if not email.strip() or "@" not in email:
            raise ValueError("A valid email address is required")
        if len(cart) == 0:
            raise ValueError("Cart is empty")
        payment_id = self._gateway.pay(cart.total)
        self._notifier.send(email, f"Payment successful: {payment_id}")
        return payment_id


def get_payment_mode() -> str:
    return os.getenv("PAYMENT_MODE", "sandbox")


class AsyncPaymentStatus:
    def __init__(self, client: object) -> None:
        self._client = client

    async def get_status(self, payment_id: str) -> str:
        data = await self._client.fetch_status(payment_id)
        return data["status"]
