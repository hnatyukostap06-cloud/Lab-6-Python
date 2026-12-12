"""Application services, pricing strategies and structural interfaces."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol, TypedDict
from .models import Cart, InventoryItem, Product
from .repositories import Repository
from .value_objects import Money


class DiscountPolicy(ABC):
    @abstractmethod
    def apply(self, total: Money) -> Money: ...


class NoDiscount(DiscountPolicy):
    def apply(self, total: Money) -> Money:
        return total


class PercentageDiscount(DiscountPolicy):
    def __init__(self, percent: DecimalLike) -> None:
        if not 0 <= float(percent) <= 100:
            raise ValueError("Знижка має бути від 0 до 100 відсотків")
        self.percent = float(percent)

    def apply(self, total: Money) -> Money:
        return Money(total.amount * Decimal(str(100 - self.percent)) / Decimal("100"), total.currency)


DecimalLike = int | float


class PaymentGateway(Protocol):
    def pay(self, amount: Money) -> str: ...


class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> None: ...


class DemoPaymentGateway:
    def pay(self, amount: Money) -> str:
        print(f"Оплата успішна: {amount}")
        return "PAY-DEMO-001"


class ConsoleNotifier:
    def send(self, recipient: str, message: str) -> None:
        print(f"Повідомлення для {recipient}: {message}")


class ProductPayload(TypedDict):
    id: int
    name: str
    category_id: int
    price: float
    currency: str
    description: str


@dataclass(frozen=True, slots=True)
class CheckoutResult:
    charged: Money
    payment_reference: str
    item_count: int


class CheckoutService:
    def __init__(self, gateway: PaymentGateway, notifier: Notifier, policy: DiscountPolicy) -> None:
        self._gateway = gateway
        self._notifier = notifier
        self._policy = policy

    def checkout(self, cart: Cart, email: str) -> CheckoutResult:
        if len(cart) == 0:
            raise ValueError("Не можна оформити порожній кошик")
        total = self._policy.apply(cart.total)
        reference = self._gateway.pay(total)
        self._notifier.send(email, f"Замовлення оплачено на суму {total}; платіж {reference}")
        return CheckoutResult(total, reference, len(cart))


class InventoryService:
    def __init__(self, products: Repository[Product]) -> None:
        self._products = products

    def register(self, product: Product) -> None:
        self._products.add(product)

    def find(self, product_id: int) -> Product | None:
        return self._products.get(product_id)


def total_stock_value(items: list[InventoryItem]) -> Money:
    if not items:
        return Money(Decimal("0"))

    total = items[0].product.price * items[0].quantity
    for item in items[1:]:
        item_value = item.product.price * item.quantity
        if item_value.currency != total.currency:
            raise ValueError("Не можна підсумовувати різні валюти")
        total += item_value
    return total
