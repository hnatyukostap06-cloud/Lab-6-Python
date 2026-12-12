from decimal import Decimal

import pytest

from shop.models import Category, InventoryItem, Product, StoreCatalog
from shop.repositories import InMemoryRepository
from shop.value_objects import Money
from shop.config import StockConfig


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


@pytest.fixture(scope="module")
def module_stock_config():
    config = StockConfig(5)
    try:
        yield config
    finally:
        pass


@pytest.fixture
def isolated_fixture_resource(tmp_path):
    resource = tmp_path / "fixture-resource.txt"
    resource.write_text("fixture state", encoding="utf-8")
    try:
        yield resource
    finally:
        resource.unlink(missing_ok=True)
