from decimal import Decimal

import pytest

from shop.models import Product
from shop.repositories import InMemoryProductRepository
from shop.services import Catalog, ShopConfig


def test_add_and_search(catalog):
    assert [p.sku for p in catalog.search("KEY") ] == ["A-1"]
    catalog.add(Product("D", "Keychain", "Gifts", 20, 1))
    assert len(catalog.search("key")) == 2


def test_search_empty_query(catalog):
    assert catalog.search("  ") == []


def test_filter_category_case_insensitive(catalog):
    assert [p.name for p in catalog.by_category("electronics")] == ["Keyboard", "Mouse"]
    assert catalog.by_category("unknown") == []


def test_inventory_value(catalog):
    assert catalog.inventory_value() == Decimal("5760")


def test_discounted_inventory_value(catalog):
    class TenPercentOff:
        def rate_for(self, product):
            return Decimal("0.10")

    assert catalog.discounted_inventory_value(TenPercentOff()) == Decimal("5184.00")


def test_average_stock_quantity(catalog):
    assert catalog.average_stock_quantity() == pytest.approx(16 / 3)


def test_most_expensive(catalog):
    assert catalog.most_expensive().name == "Keyboard"


def test_low_stock_uses_inclusive_limit(catalog):
    assert {p.sku for p in catalog.low_stock()} == {"B-2"}


def test_empty_catalog_behaviors():
    catalog = Catalog()
    assert catalog.inventory_value() == Decimal("0")
    assert catalog.average_stock_quantity() is None
    assert catalog.most_expensive() is None
    assert catalog.search("anything") == []


def test_low_stock_includes_quantity_at_threshold(product_factory):
    catalog = Catalog(config=ShopConfig(minimum_stock=2))
    below = product_factory(sku="BELOW", quantity=1)
    at_limit = product_factory(sku="LIMIT", quantity=2)
    above = product_factory(sku="ABOVE", quantity=3)
    for product in (below, at_limit, above):
        catalog.add(product)

    assert {product.sku for product in catalog.low_stock()} == {"BELOW", "LIMIT"}


def test_duplicate_sku_rejected(products):
    repository = InMemoryProductRepository()
    repository.add(products[0])
    with pytest.raises(ValueError, match="Duplicate SKU"):
        repository.add(products[0])


def test_repository_missing_sku_returns_none():
    assert InMemoryProductRepository().get("missing") is None


@pytest.mark.parametrize("minimum", [-1, 1.2, True])
def test_invalid_minimum_stock(minimum):
    with pytest.raises(ValueError, match="non-negative integer"):
        ShopConfig(minimum)


def test_shop_config_reads_minimum_stock_from_environment(monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", "4")
    assert ShopConfig.from_environment() == ShopConfig(minimum_stock=4)


def test_shop_config_defaults_when_environment_variable_is_missing(monkeypatch):
    monkeypatch.delenv("SHOP_MINIMUM_STOCK", raising=False)
    assert ShopConfig.from_environment() == ShopConfig()


@pytest.mark.parametrize("value", ["not-an-integer", "1.5", "-1"])
def test_invalid_environment_stock_configuration(value, monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", value)
    with pytest.raises(ValueError):
        ShopConfig.from_environment()
