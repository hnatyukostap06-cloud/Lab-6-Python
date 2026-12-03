from dataclasses import dataclass, field
import math


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    category: str
    price: float
    quantity: int

    def __post_init__(self) -> None:
        if isinstance(self.product_id, bool) or not isinstance(self.product_id, int):
            raise ValueError("Product ID must be a positive integer")
        if self.product_id <= 0:
            raise ValueError("Product ID must be positive")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Product name cannot be empty")
        if not isinstance(self.category, str) or not self.category.strip():
            raise ValueError("Product category cannot be empty")
        if not _is_number(self.price) or not math.isfinite(self.price):
            raise ValueError("Price must be a finite number")
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if isinstance(self.quantity, bool) or not isinstance(self.quantity, int):
            raise ValueError("Quantity must be an integer")
        if self.quantity < 0:
            raise ValueError("Quantity cannot be negative")

    @property
    def stock_value(self) -> float:
        return self.price * self.quantity


@dataclass
class ProductCatalog:
    products: list[Product] = field(default_factory=list)

    def add(self, product: Product) -> None:
        if not isinstance(product, Product):
            raise TypeError("Only Product instances can be added")
        if self.find_by_id(product.product_id) is not None:
            raise ValueError("Product already exists")
        self.products.append(product)

    def find_by_id(self, product_id: int) -> Product | None:
        return next((p for p in self.products if p.product_id == product_id), None)

    def search(self, text: str) -> list[Product]:
        if not isinstance(text, str):
            raise TypeError("Search text must be a string")
        needle = text.strip().casefold()
        if not needle:
            return []
        return [p for p in self.products if needle in p.name.casefold()]

    def filter_by_category(self, category: str) -> list[Product]:
        if not isinstance(category, str):
            raise TypeError("Category must be a string")
        return [p for p in self.products if p.category.casefold() == category.strip().casefold()]

    @property
    def inventory_value(self) -> float:
        return sum(p.stock_value for p in self.products)

    @property
    def most_expensive(self) -> Product | None:
        return max(self.products, key=lambda p: p.price, default=None)
