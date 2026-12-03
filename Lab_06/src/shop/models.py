"""Domain models and validation."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Product:
    sku: str
    name: str
    category: str
    price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        if not self.sku.strip():
            raise ValueError("SKU must not be empty")
        if not self.name.strip():
            raise ValueError("Product name must not be empty")
        if not self.category.strip():
            raise ValueError("Category must not be empty")
        price = Decimal(str(self.price))
        if not price.is_finite() or price <= 0:
            raise ValueError("Price must be a positive finite number")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int) or self.quantity < 0:
            raise ValueError("Quantity must be a non-negative integer")
        object.__setattr__(self, "price", price)
