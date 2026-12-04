import asyncio
from decimal import Decimal
from unittest.mock import Mock, call, create_autospec

import pytest

from shop.repositories import ProductRepository
from shop.services import Catalog, DiscountPolicy, StockProvider


def test_catalog_interacts_with_repository(products):
    repo = create_autospec(ProductRepository, instance=True, spec_set=True)
    repo.all.return_value = products
    catalog = Catalog(repository=repo)
    assert catalog.search("mouse") == [products[1]]
    repo.all.assert_called_once_with()


def test_add_delegates_to_repository(products):
    repo = create_autospec(ProductRepository, instance=True, spec_set=True)
    Catalog(repository=repo).add(products[0])
    repo.add.assert_called_once_with(products[0])


def test_repository_failure_propagates(products):
    repo = create_autospec(ProductRepository, instance=True, spec_set=True)
    repo.add.side_effect = RuntimeError("storage unavailable")
    with pytest.raises(RuntimeError, match="storage unavailable"):
        Catalog(repository=repo).add(products[0])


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


def test_async_stock_provider(products):
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.side_effect = [8, 2, 0]
    catalog = Catalog()
    for item in products:
        catalog.add(item)
    refreshed = asyncio.run(catalog.refresh_stock(provider))
    assert [p.quantity for p in refreshed] == [8, 2, 0]
    assert provider.get_quantity.await_count == 3


@pytest.mark.parametrize("quantity", [-1, 1.5, True])
def test_async_provider_invalid_quantity(products, quantity):
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.return_value = quantity
    catalog = Catalog()
    catalog.add(products[0])
    with pytest.raises(ValueError, match="Invalid quantity"):
        asyncio.run(catalog.refresh_stock(provider))


def test_async_provider_failure_propagates(products):
    provider = create_autospec(StockProvider, instance=True, spec_set=True)
    provider.get_quantity.side_effect = TimeoutError("provider timeout")
    catalog = Catalog()
    catalog.add(products[0])
    with pytest.raises(TimeoutError, match="timeout"):
        asyncio.run(catalog.refresh_stock(provider))
