import pytest

from application.config import ShopConfig
from application.services import Catalog


@pytest.mark.integration
def test_catalog_uses_environment_configuration(monkeypatch, product_factory):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", "2")
    catalog = Catalog(config=ShopConfig.from_environment())

    for sku, quantity in (("LOW", 1), ("AT-LIMIT", 2), ("AVAILABLE", 3)):
        catalog.add(product_factory(sku=sku, quantity=quantity))

    assert {product.sku for product in catalog.low_stock()} == {"LOW", "AT-LIMIT"}
