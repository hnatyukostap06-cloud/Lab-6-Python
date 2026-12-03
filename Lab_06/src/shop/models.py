"""Shopping cart and product domain models."""

from dataclasses import dataclass, field

from .value_objects import Money


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    price: Money

    def __post_init__(self) -> None:
        if isinstance(self.product_id, bool) or not isinstance(self.product_id, int) or self.product_id <= 0:
            raise ValueError("Product id must be positive")
        if not self.name.strip():
            raise ValueError("Product name cannot be empty")


@dataclass
class CartItem:
    product: Product
    quantity: int

    def __post_init__(self) -> None:
        if (
            isinstance(self.quantity, bool)
            or not isinstance(self.quantity, int)
            or self.quantity <= 0
        ):
            raise ValueError("Quantity must be positive")

    @property
    def total(self) -> Money:
        return Money(self.product.price.amount * self.quantity, self.product.price.currency)


@dataclass
class Cart:
    items: list[CartItem] = field(default_factory=list)

    def add(self, product: Product, quantity: int = 1) -> None:
        self.items.append(CartItem(product, quantity))

    def __len__(self) -> int:
        return len(self.items)

    def __contains__(self, product_id: int) -> bool:
        return any(item.product.product_id == product_id for item in self.items)

    @property
    def total(self) -> Money:
        if not self.items:
            return Money(0)
        currency = self.items[0].product.price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total + item.total
        return total
