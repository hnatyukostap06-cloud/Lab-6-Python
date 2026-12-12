"""Domain entities for the online shop."""
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterator
from .value_objects import Money


@dataclass(frozen=True, slots=True)
class Category:
    id: int
    name: str
    description: str = ""

    def __post_init__(self) -> None:
        if self.id <= 0 or not self.name.strip():
            raise ValueError("Категорія повинна мати додатний id та назву")


@dataclass(slots=True)
class Product:
    id: int
    name: str
    category: Category
    _price: Money
    description: str = ""

    def __post_init__(self) -> None:
        if self.id <= 0 or not self.name.strip():
            raise ValueError("Товар повинен мати додатний id та назву")

    @property
    def price(self) -> Money:
        return self._price

    @price.setter
    def price(self, value: Money) -> None:
        if not isinstance(value, Money):
            raise TypeError("Ціна товару має бути об'єктом Money")
        self._price = value

    def __str__(self) -> str:
        return f"{self.name} — {self.price}"

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name!r}, price={self.price!r})"


@dataclass(slots=True)
class InventoryItem:
    product: Product
    _quantity: int = 0

    def __post_init__(self) -> None:
        if self._quantity < 0:
            raise ValueError("Залишок не може бути від'ємним")

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("Залишок не може бути від'ємним")
        self._quantity = value

    @property
    def stock_value(self) -> Money:
        return self.product.price * max(0, self.quantity - 1)

    def restock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Поповнення має бути додатним")
        self.quantity += quantity

    def take(self, quantity: int) -> None:
        if quantity <= 0 or quantity > self.quantity:
            raise ValueError("Некоректна кількість або недостатній залишок")
        self.quantity -= quantity


@dataclass(slots=True)
class CartItem:
    product: Product
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Кількість у кошику має бути додатною")

    @property
    def total(self) -> Money:
        return self.product.price * self.quantity


@dataclass(slots=True)
class Cart:
    _items: list[CartItem] = field(default_factory=list)

    def add(self, product: Product, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Кількість має бути додатною")
        for item in self._items:
            if item.product.id == product.id:
                item.quantity += quantity
                return
        self._items.append(CartItem(product, quantity))

    def remove(self, product_id: int) -> bool:
        for item in self._items:
            if item.product.id == product_id:
                self._items.remove(item)
                return True
        return False

    @property
    def items(self) -> tuple[CartItem, ...]:
        return tuple(self._items)

    @property
    def total(self) -> Money:
        total = Money(Decimal("0"))
        for item in self._items:
            total += item.total
        return total

    def __len__(self) -> int:
        return sum(item.quantity for item in self._items)

    def __iter__(self) -> Iterator[CartItem]:
        return iter(self._items)

    def __contains__(self, product_id: object) -> bool:
        return isinstance(product_id, int) and any(i.product.id == product_id for i in self._items)


@dataclass(slots=True)
class StoreCatalog:
    _products: dict[int, Product] = field(default_factory=dict)

    def add(self, product: Product) -> None:
        if product.id in self._products:
            raise ValueError(f"Товар з id={product.id} уже існує")
        self._products[product.id] = product

    def get(self, product_id: int) -> Product | None:
        return self._products.get(product_id)

    def search(self, text: str) -> list[Product]:
        query = text.casefold().strip()
        return [p for p in self._products.values() if query in p.name.casefold() or query in p.description.casefold()]

    def by_category(self, category: Category) -> list[Product]:
        return [p for p in self._products.values() if p.category.id == category.id]

    def most_expensive(self) -> Product | None:
        return max(self._products.values(), key=lambda p: p.price.amount, default=None)

    def __len__(self) -> int:
        return len(self._products)

    def __iter__(self) -> Iterator[Product]:
        return iter(self._products.values())
