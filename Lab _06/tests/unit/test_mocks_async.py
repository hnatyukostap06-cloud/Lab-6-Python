from unittest.mock import Mock, AsyncMock
import pytest
from shop.models import Product
from shop.services import CatalogService
from shop.external import AsyncStockProvider


def test_repository_mock_return_value(laptop):
    repository = Mock()
    repository.get_by_id.return_value = laptop
    service = CatalogService(repository)
    assert service.get_product(1) == laptop
    repository.get_by_id.assert_called_once_with(1)


def test_repository_mock_side_effect():
    repository = Mock()
    repository.get_by_id.side_effect = RuntimeError("Storage unavailable")
    service = CatalogService(repository)
    with pytest.raises(RuntimeError, match="Storage unavailable"):
        service.get_product(1)


def test_repository_interaction_assertion(laptop):
    repository = Mock()
    service = CatalogService(repository)
    service.add_product(laptop)
    repository.add.assert_called_once_with(laptop)


@pytest.mark.asyncio
async def test_async_stock_provider_uses_async_mock():
    client = Mock()
    client.fetch_stock = AsyncMock(return_value={"quantity": 17})
    provider = AsyncStockProvider(client)
    assert await provider.get_remote_stock(1) == 17
    client.fetch_stock.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_async_stock_provider_propagates_failure():
    client = Mock()
    client.fetch_stock = AsyncMock(side_effect=ConnectionError("Provider offline"))
    provider = AsyncStockProvider(client)
    with pytest.raises(ConnectionError, match="offline"):
        await provider.get_remote_stock(1)
