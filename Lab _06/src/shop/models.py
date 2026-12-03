from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    category: str
    price: float
    quantity: int

    def __post_init__(self) -> None:
        if self.product_id <= 0:
            raise ValueError("Product ID must be positive")
        if not self.name.strip():
            raise ValueError("Product name cannot be empty")
        if not self.category.strip():
            raise ValueError("Product category cannot be empty")
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if self.quantity < 0:
            raise ValueError("Quantity cannot be negative")

    @property
    def stock_value(self) -> float:
        return self.price * self.quantity


@dataclass
class ProductCatalog:
    products: list[Product] = field(default_factory=list)

    def add(self, product: Product) -> None:
        if self.find_by_id(product.product_id) is not None:
            raise ValueError("Product already exists")
        self.products.append(product)

    def find_by_id(self, product_id: int) -> Product | None:
        return next((p for p in self.products if p.product_id == product_id), None)

    def search(self, text: str) -> list[Product]:
        needle = text.strip().casefold()
        if not needle:
            return []
        return [p for p in self.products if needle in p.name.casefold()]

    def filter_by_category(self, category: str) -> list[Product]:
        return [p for p in self.products if p.category.casefold() == category.strip().casefold()]

    @property
    def inventory_value(self) -> float:
        return sum(p.stock_value for p in self.products)

    @property
    def most_expensive(self) -> Product | None:
        return max(self.products, key=lambda p: p.price, default=None)
