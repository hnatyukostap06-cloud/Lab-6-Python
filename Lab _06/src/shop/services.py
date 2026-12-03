from dataclasses import dataclass
from .models import Product, ProductCatalog


@dataclass(frozen=True)
class ShopConfig:
    minimum_stock: int = 5

    def __post_init__(self) -> None:
        if self.minimum_stock < 0:
            raise ValueError("Minimum stock cannot be negative")


class DiscountService:
    def __init__(self, percent: float) -> None:
        if not 0 <= percent <= 100:
            raise ValueError("Discount must be between 0 and 100")
        self.percent = percent

    def apply(self, price: float) -> float:
        if price < 0:
            raise ValueError("Price cannot be negative")
        return price * (1 - self.percent / 100)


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
