from decimal import Decimal

import pytest

from shop_project.shop.models import Category, InventoryItem, Product, StoreCatalog
from shop_project.shop.repositories import InMemoryRepository
from shop_project.shop.value_objects import Money


@pytest.fixture
def electronics():
    return Category(1, "Електроніка", "Техніка")


@pytest.fixture
def products(electronics):
    phone = Product(1, "Phone One", electronics, Money(Decimal("12000")))
    mouse = Product(2, "Nova Mouse", electronics, Money(Decimal("900")), "Бездротова")
    laptop = Product(3, "Laptop Pro", electronics, Money(Decimal("30000")))
    return phone, mouse, laptop


@pytest.fixture
def catalog(products):
    result = StoreCatalog()
    for product in products:
        result.add(product)
    return result


@pytest.fixture
def inventory(products):
    _, mouse, laptop = products
    return InventoryItem(mouse, 3), InventoryItem(laptop, 20)


@pytest.fixture
def product_repository(products):
    repository = InMemoryRepository()
    for product in products:
        repository.add(product)
    return repository


@pytest.fixture
def product_factory():
    def create_product(
        product_id=100,
        name="Factory Phone",
        price="1000",
    ):
        category = Category(10, "Factory category")
        return Product(
            product_id,
            name,
            category,
            Money(Decimal(price)),
        )

    return create_product
