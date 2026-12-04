"""Domain models and validation."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True, slots=True)
class Product:
    sku: str
    name: str
    category: str
    price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        for label, value in (
            ("SKU", self.sku),
            ("Product name", self.name),
            ("Category", self.category),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{label} must not be empty")
        if isinstance(self.price, bool):
            raise ValueError("Price must be a positive finite number")
        try:
            price = Decimal(str(self.price))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("Price must be a positive finite number") from exc
        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be a positive finite number")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int) or self.quantity < 0:
            raise ValueError("Quantity must be a non-negative integer")
        object.__setattr__(self, "price", price)
