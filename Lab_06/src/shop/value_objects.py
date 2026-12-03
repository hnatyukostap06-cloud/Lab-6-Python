"""Immutable value objects used by the shop domain."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True, slots=True)
class Money:
    amount: float
    currency: str = "UAH"

    def __post_init__(self) -> None:
        if not isfinite(self.amount) or self.amount < 0:
            raise ValueError("Amount must be finite and cannot be negative")
        if not self.currency:
            raise ValueError("Currency cannot be empty")

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)
