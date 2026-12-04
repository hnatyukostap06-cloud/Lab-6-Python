from decimal import Decimal

import pytest

from application.config import ShopConfig
from application.models import Product
from application.services import Catalog


@pytest.fixture
def products():
    return [
        Product("A-1", "Keyboard", "Electronics", Decimal("1200"), 4),
        Product("B-2", "Mouse", "Electronics", Decimal("500"), 0),
        Product("C-3", "Notebook", "Stationery", Decimal("80"), 12),
    ]


@pytest.fixture(autouse=True)
def clear_shop_minimum_stock(monkeypatch):
    monkeypatch.delenv("SHOP_MINIMUM_STOCK", raising=False)


@pytest.fixture
def catalog(products):
    result = Catalog(config=ShopConfig(minimum_stock=2))
    for product in products:
        result.add(product)
    return result


@pytest.fixture(
    params=[0, 2, 3],
    ids=["empty-stock", "at-threshold", "above-threshold"],
)
def stock_threshold_product(request, product_factory):
    return product_factory(
        sku=f"STOCK-{request.param}",
        quantity=request.param,
    )


@pytest.fixture(scope="module")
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
