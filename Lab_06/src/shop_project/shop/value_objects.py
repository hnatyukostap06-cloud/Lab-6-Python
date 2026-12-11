"""Immutable value objects used by the online shop."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True, slots=True)
class Money:
    amount: Decimal
    currency: str = "UAH"

    def __post_init__(self) -> None:
        value = Decimal(str(self.amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if value < 0:
            raise ValueError("Сума не може бути від'ємною")
        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("Код валюти має містити три літери")
        object.__setattr__(self, "amount", value)
        object.__setattr__(self, "currency", self.currency.upper())

    def _same_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Не можна виконувати операцію з різними валютами")

    def __add__(self, other: "Money") -> "Money":
        self._same_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, quantity: int) -> "Money":
        if quantity < 0:
            raise ValueError("Кількість не може бути від'ємною")
        return Money(self.amount * quantity, self.currency)

    def __str__(self) -> str:
        return f"{self.amount:.2f} {self.currency}"
