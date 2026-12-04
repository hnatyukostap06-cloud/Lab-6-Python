"""Catalog operations and async stock processing."""

import asyncio
import math
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from typing import Protocol

from .config import ShopConfig
from .models import Product
from .repositories import InMemoryProductRepository, ProductRepository


class DiscountPolicy(Protocol):
    def rate_for(self, product: Product) -> Decimal: ...


class StockProvider(Protocol):
    async def get_quantity(self, sku: str) -> int: ...


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int = 3
    delay_seconds: float = 0.0

    def __post_init__(self) -> None:
        if (
            isinstance(self.max_attempts, bool)
            or not isinstance(self.max_attempts, int)
            or self.max_attempts < 1
        ):
            raise ValueError("max_attempts must be a positive integer")
        if isinstance(self.delay_seconds, bool) or not isinstance(self.delay_seconds, (int, float)):
            raise ValueError("delay_seconds must be a finite non-negative number")
        try:
            is_finite = math.isfinite(self.delay_seconds)
        except OverflowError:
            is_finite = False
        if not is_finite or self.delay_seconds < 0:
            raise ValueError("delay_seconds must be a finite non-negative number")


class Catalog:
    def __init__(
        self,
        repository: ProductRepository | None = None,
        config: ShopConfig | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        self.repository = repository if repository is not None else InMemoryProductRepository()
        self.config = config if config is not None else ShopConfig()
        self.retry_policy = retry_policy if retry_policy is not None else RetryPolicy()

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
            quantity = await self._get_quantity(provider, product.sku)
            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
                raise ValueError(f"Invalid quantity from provider for {product.sku}")
            updated = replace(product, quantity=quantity)
            refreshed.append(updated)
        return refreshed

    async def _get_quantity(self, provider: StockProvider, sku: str) -> int:
        attempts = 0
        while True:
            try:
                return await provider.get_quantity(sku)
            except TimeoutError:
                attempts += 1
                if attempts >= self.retry_policy.max_attempts:
                    raise
                await asyncio.sleep(self.retry_policy.delay_seconds)
