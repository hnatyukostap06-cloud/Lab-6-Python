import asyncio
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, Mock, call, create_autospec

import pytest

from application.config import ShopConfig
from application.models import Product
from application.repositories import InMemoryProductRepository, ProductRepository
from application.services import Catalog, DiscountPolicy, RetryPolicy, StockProvider


def test_add_and_search(catalog):
    assert [product.sku for product in catalog.search("KEY")] == ["A-1"]
    catalog.add(Product("D", "Keychain", "Gifts", 20, 1))
    assert len(catalog.search("key")) == 2


def test_search_empty_query(catalog):
    assert catalog.search("  ") == []


def test_filter_category_case_insensitive(catalog):
    assert [product.name for product in catalog.by_category("electronics")] == ["Keyboard", "Mouse"]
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
    assert {product.sku for product in catalog.low_stock()} == {"B-2"}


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


def test_parameterized_fixture_covers_stock_threshold(stock_threshold_product):
    catalog = Catalog(config=ShopConfig(minimum_stock=2))
    catalog.add(stock_threshold_product)

    assert bool(catalog.low_stock()) is (stock_threshold_product.quantity <= 2)


def test_duplicate_sku_rejected(products):
    repository = InMemoryProductRepository()
    repository.add(products[0])
    with pytest.raises(ValueError, match="Duplicate SKU"):
        repository.add(products[0])


def test_repository_missing_sku_returns_none():
    assert InMemoryProductRepository().get("missing") is None


def test_catalog_interacts_with_repository(products):
    repository = create_autospec(ProductRepository, instance=True, spec_set=True)
    repository.all.return_value = products
    catalog = Catalog(repository=repository)
    assert catalog.search("mouse") == [products[1]]
    repository.all.assert_called_once_with()


def test_add_delegates_to_repository(products):
    repository = create_autospec(ProductRepository, instance=True, spec_set=True)
    Catalog(repository=repository).add(products[0])
    repository.add.assert_called_once_with(products[0])


def test_monkeypatch_replaces_repository_method_with_magicmock(monkeypatch, products):
    repository = InMemoryProductRepository()
    all_products = MagicMock(return_value=products)
    monkeypatch.setattr(repository, "all", all_products)

    assert Catalog(repository=repository).search("mouse") == [products[1]]
    all_products.assert_called_once_with()


def test_repository_failure_propagates(products):
    repository = create_autospec(ProductRepository, instance=True, spec_set=True)
    repository.add.side_effect = RuntimeError("storage unavailable")
    with pytest.raises(RuntimeError, match="storage unavailable"):
        Catalog(repository=repository).add(products[0])


def test_discount_policy_return_value_and_interactions(catalog, products):
    policy = create_autospec(DiscountPolicy, instance=True, spec_set=True)
    policy.rate_for.return_value = Decimal("0.10")

    assert catalog.discounted_inventory_value(policy) == Decimal("5184.00")
    policy.rate_for.assert_has_calls([call(product) for product in products])


@pytest.mark.parametrize(
    ("rate", "expected"),
    [(Decimal("0"), Decimal("5760")), (Decimal("1"), Decimal("0"))],
    ids=["no-discount", "full-discount"],
)
def test_discount_rate_boundaries(catalog, rate, expected):
    policy = Mock(spec=DiscountPolicy)
    policy.rate_for.return_value = rate

    assert catalog.discounted_inventory_value(policy) == expected


def test_discount_policy_failure_propagates(catalog, products):
    policy = create_autospec(DiscountPolicy, instance=True, spec_set=True)
    policy.rate_for.side_effect = RuntimeError("pricing unavailable")

    with pytest.raises(RuntimeError, match="pricing unavailable"):
        catalog.discounted_inventory_value(policy)

    policy.rate_for.assert_called_once_with(products[0])


@pytest.mark.parametrize("rate", [Decimal("-0.01"), Decimal("1.01"), Decimal("NaN"), "invalid"])
def test_invalid_discount_rate_is_rejected(catalog, rate):
    policy = Mock(spec=DiscountPolicy)
    policy.rate_for.return_value = rate

    with pytest.raises(ValueError, match="Discount rate"):
        catalog.discounted_inventory_value(policy)


@pytest.mark.parametrize(
    "values",
    [
        {"max_attempts": 0},
        {"max_attempts": True},
        {"delay_seconds": -0.1},
        {"delay_seconds": float("inf")},
        {"delay_seconds": True},
        {"delay_seconds": "0.1"},
        {"delay_seconds": 10**1000},
    ],
)
def test_retry_policy_rejects_invalid_values(values):
    with pytest.raises(ValueError):
        RetryPolicy(**values)


def test_async_stock_provider_retries_timeouts(products, monkeypatch):
    sleep = AsyncMock()
    monkeypatch.setattr("application.services.asyncio.sleep", sleep)
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.side_effect = [TimeoutError("temporary"), 8]
    catalog = Catalog(retry_policy=RetryPolicy(max_attempts=2, delay_seconds=0.01))
    catalog.add(products[0])

    refreshed = asyncio.run(catalog.refresh_stock(provider))

    assert refreshed[0].quantity == 8
    provider.get_quantity.assert_has_awaits([call(products[0].sku), call(products[0].sku)])
    sleep.assert_awaited_once_with(0.01)


def test_async_stock_provider(products):
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.side_effect = [8, 2, 0]
    catalog = Catalog()
    for product in products:
        catalog.add(product)

    refreshed = asyncio.run(catalog.refresh_stock(provider))

    assert [product.quantity for product in refreshed] == [8, 2, 0]
    assert provider.get_quantity.await_count == 3


@pytest.mark.parametrize("quantity", [-1, 1.5, True])
def test_async_provider_invalid_quantity(products, quantity):
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.return_value = quantity
    catalog = Catalog()
    catalog.add(products[0])
    with pytest.raises(ValueError, match="Invalid quantity"):
        asyncio.run(catalog.refresh_stock(provider))


def test_async_provider_failure_propagates(products, monkeypatch):
    sleep = AsyncMock()
    monkeypatch.setattr("application.services.asyncio.sleep", sleep)
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.side_effect = TimeoutError("provider timeout")
    catalog = Catalog()
    catalog.add(products[0])

    with pytest.raises(TimeoutError, match="timeout"):
        asyncio.run(catalog.refresh_stock(provider))

    assert provider.get_quantity.await_count == 3
    assert sleep.await_count == 2
