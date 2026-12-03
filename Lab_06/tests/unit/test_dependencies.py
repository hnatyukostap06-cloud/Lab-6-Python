import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from shop.services import Catalog


def test_catalog_interacts_with_repository(products):
    repo = Mock()
    repo.all.return_value = products
    catalog = Catalog(repository=repo)
    assert catalog.search("mouse") == [products[1]]
    repo.all.assert_called_once_with()


def test_add_delegates_to_repository(products):
    repo = Mock()
    Catalog(repository=repo).add(products[0])
    repo.add.assert_called_once_with(products[0])


def test_repository_failure_propagates(products):
    repo = Mock()
    repo.add.side_effect = RuntimeError("storage unavailable")
    with pytest.raises(RuntimeError, match="storage unavailable"):
        Catalog(repository=repo).add(products[0])


def test_async_stock_provider(products):
    provider = AsyncMock()
    provider.get_quantity.side_effect = [8, 2, 0]
    catalog = Catalog()
    for item in products:
        catalog.add(item)
    refreshed = asyncio.run(catalog.refresh_stock(provider))
    assert [p.quantity for p in refreshed] == [8, 2, 0]
    assert provider.get_quantity.await_count == 3


def test_async_provider_invalid_quantity(products):
    provider = AsyncMock(return_value=-1)
    catalog = Catalog()
    catalog.add(products[0])
    with pytest.raises(ValueError, match="Invalid quantity"):
        asyncio.run(catalog.refresh_stock(provider))


def test_async_provider_failure_propagates(products):
    provider = AsyncMock()
    provider.get_quantity.side_effect = TimeoutError("provider timeout")
    catalog = Catalog()
    catalog.add(products[0])
    with pytest.raises(TimeoutError, match="timeout"):
        asyncio.run(catalog.refresh_stock(provider))
