from decimal import Decimal

import pytest

from shop.models import Product
from shop.services import Catalog, ShopConfig


@pytest.fixture
def products():
    return [
        Product("A-1", "Keyboard", "Electronics", Decimal("1200"), 4),
        Product("B-2", "Mouse", "Electronics", Decimal("500"), 0),
        Product("C-3", "Notebook", "Stationery", Decimal("80"), 12),
    ]


@pytest.fixture
def catalog(products):
    result = Catalog(config=ShopConfig(minimum_stock=2))
    for product in products:
        result.add(product)
    return result


@pytest.fixture
def product_factory():
    def create(
        *,
        sku="FACTORY-1",
        name="Factory product",
        category="Test",
        price=Decimal("10.00"),
        quantity=1,
    ):
        return Product(sku, name, category, price, quantity)

    return create
