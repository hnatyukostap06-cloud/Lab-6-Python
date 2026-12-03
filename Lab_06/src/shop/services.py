"""Catalog operations and async stock processing."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from .models import Product
from .repositories import InMemoryProductRepository, ProductRepository


@dataclass(frozen=True, slots=True)
class ShopConfig:
    minimum_stock: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.minimum_stock, bool) or not isinstance(self.minimum_stock, int) or self.minimum_stock < 0:
            raise ValueError("Minimum stock must be a non-negative integer")


class StockProvider(Protocol):
    async def get_quantity(self, sku: str) -> int: ...


class Catalog:
    def __init__(self, repository: ProductRepository | None = None, config: ShopConfig | None = None) -> None:
        self.repository = repository or InMemoryProductRepository()
        self.config = config or ShopConfig()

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

    def most_expensive(self) -> Product | None:
        products = self.repository.all()
        return max(products, key=lambda p: p.price) if products else None

    def low_stock(self) -> list[Product]:
        return [p for p in self.repository.all() if p.quantity <= self.config.minimum_stock]

    async def refresh_stock(self, provider: StockProvider) -> list[Product]:
        """Return current products with quantities refreshed from an external provider."""
        from dataclasses import replace

        refreshed = []
        for product in self.repository.all():
            quantity = await provider.get_quantity(product.sku)
            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
                raise ValueError(f"Invalid quantity from provider for {product.sku}")
            updated = replace(product, quantity=quantity)
            refreshed.append(updated)
        return refreshed
