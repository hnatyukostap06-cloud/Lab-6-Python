from dataclasses import dataclass
import math
from .models import Product, ProductCatalog


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@dataclass(frozen=True)
class ShopConfig:
    minimum_stock: int = 5

    def __post_init__(self) -> None:
        if isinstance(self.minimum_stock, bool) or not isinstance(self.minimum_stock, int):
            raise ValueError("Minimum stock must be an integer")
        if self.minimum_stock < 0:
            raise ValueError("Minimum stock cannot be negative")


class DiscountService:
    def __init__(self, percent: float) -> None:
        if not _is_number(percent) or not math.isfinite(percent) or not 0 <= percent <= 100:
            raise ValueError("Discount must be a finite number between 0 and 100")
        self.percent = percent

    def apply(self, price: float) -> float:
        if not _is_number(price) or not math.isfinite(price) or price < 0:
            raise ValueError("Price must be a finite non-negative number")
        return price * (1 - self.percent / 100)


class PricingService:
    """Обчислює кінцеву ціну товару через передану залежність знижки."""

    def __init__(self, discount_service: DiscountService) -> None:
        self.discount_service = discount_service

    def price_after_discount(self, product: Product) -> float:
        if not isinstance(product, Product):
            raise TypeError("Expected a Product instance")
        return self.discount_service.apply(product.price)


class InventoryService:
    def __init__(self, config: ShopConfig) -> None:
        self.config = config

    def low_stock(self, catalog: ProductCatalog) -> list[Product]:
        return [p for p in catalog.products if p.quantity < self.config.minimum_stock]


class CatalogService:
    def __init__(self, repository) -> None:
        self.repository = repository

    def get_product(self, product_id: int) -> Product | None:
        return self.repository.get_by_id(product_id)

    def add_product(self, product: Product) -> None:
        self.repository.add(product)
