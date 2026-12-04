"""Application configuration."""

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ShopConfig:
    minimum_stock: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.minimum_stock, bool) or not isinstance(self.minimum_stock, int) or self.minimum_stock < 0:
            raise ValueError("Minimum stock must be a non-negative integer")

    @classmethod
    def from_environment(cls) -> "ShopConfig":
        raw_value = os.environ.get("SHOP_MINIMUM_STOCK")
        if raw_value is None:
            return cls()
        try:
            minimum_stock = int(raw_value)
        except ValueError as exc:
            raise ValueError("SHOP_MINIMUM_STOCK must be an integer") from exc
        return cls(minimum_stock=minimum_stock)
