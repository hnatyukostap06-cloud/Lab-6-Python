"""Catalog operations and async stock processing."""

import os
from dataclasses import dataclass
from dataclasses import replace
from decimal import Decimal, InvalidOperation
from typing import Protocol

from .models import Product
from .repositories import InMemoryProductRepository, ProductRepository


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


class DiscountPolicy(Protocol):
    def rate_for(self, product: Product) -> Decimal: ...


class StockProvider(Protocol):
    async def get_quantity(self, sku: str) -> int: ...


class Catalog:
    def __init__(self, repository: ProductRepository | None = None, config: ShopConfig | None = None) -> None:
        self.repository = repository if repository is not None else InMemoryProductRepository()
        self.config = config if config is not None else ShopConfig()

    def add(self, product: Product) -> None:
        self.repository.add(product)

    def search(self, query: str) -> list[Product]:
        needle = query.strip().casefold()
        if not needle:
            return []
        return [p for p in self.repository.all() if needle in p.name.casefold() or needle in p.sku.casefold()]

    def by_category(self, category: str) -> list[Product]:
        return [p for p in self.repository.all() if p.category.casefold() == category.strip().casefold()]

    def inventory_value(self) -> Decimal:
        return sum((p.price * p.quantity for p in self.repository.all()), Decimal("0"))

    def discounted_inventory_value(self, policy: DiscountPolicy) -> Decimal:
        total = Decimal("0")
        for product in self.repository.all():
            raw_rate = policy.rate_for(product)
            try:
                rate = Decimal(str(raw_rate))
            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ValueError("Discount rate must be a finite value between 0 and 1") from exc
            if not rate.is_finite() or not Decimal("0") <= rate <= Decimal("1"):
                raise ValueError("Discount rate must be a finite value between 0 and 1")
            total += product.price * product.quantity * (Decimal("1") - rate)
        return total

    def average_stock_quantity(self) -> float | None:
        products = self.repository.all()
        if not products:
            return None
        return sum(product.quantity for product in products) / len(products)

    def most_expensive(self) -> Product | None:
        products = self.repository.all()
        return max(products, key=lambda p: p.price) if products else None

    def low_stock(self) -> list[Product]:
        return [p for p in self.repository.all() if p.quantity <= self.config.minimum_stock]

    async def refresh_stock(self, provider: StockProvider) -> list[Product]:
        """Return current products with quantities refreshed from an external provider."""
        refreshed = []
        for product in self.repository.all():
            quantity = await provider.get_quantity(product.sku)
            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
                raise ValueError(f"Invalid quantity from provider for {product.sku}")
            updated = replace(product, quantity=quantity)
            refreshed.append(updated)
        return refreshed
