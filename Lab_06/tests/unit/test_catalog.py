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


def test_most_expensive(catalog):
    assert catalog.most_expensive().name == "Keyboard"


def test_low_stock_uses_inclusive_limit(catalog):
    assert {p.sku for p in catalog.low_stock()} == {"B-2"}


def test_empty_catalog_behaviors():
    catalog = Catalog()
    assert catalog.inventory_value() == Decimal("0")
    assert catalog.most_expensive() is None
    assert catalog.search("anything") == []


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
