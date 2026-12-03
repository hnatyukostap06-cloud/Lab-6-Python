"""Product repository interface and a small in-memory implementation."""

from typing import Protocol

from .models import Product


class ProductRepository(Protocol):
    def add(self, product: Product) -> None: ...

    def get(self, product_id: int) -> Product | None: ...


class InMemoryProductRepository:
    """Fake repository for local use and deterministic tests."""

    def __init__(self) -> None:
        self._products: dict[int, Product] = {}

    def add(self, product: Product) -> None:
        self._products[product.product_id] = product

    def get(self, product_id: int) -> Product | None:
        return self._products.get(product_id)
