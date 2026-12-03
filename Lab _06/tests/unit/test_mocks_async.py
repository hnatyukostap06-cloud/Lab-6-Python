from unittest.mock import MagicMock, Mock, AsyncMock
import pytest
from shop.models import Product
from shop.repositories import ProductRepository
from shop.services import CatalogService, DiscountService, PricingService
from shop.external import AsyncStockProvider


def test_repository_mock_return_value(laptop):
    repository = Mock(spec=ProductRepository)
    repository.get_by_id.return_value = laptop
    service = CatalogService(repository)
    assert service.get_product(1) == laptop
    repository.get_by_id.assert_called_once_with(1)


def test_repository_mock_side_effect():
    repository = Mock(spec=ProductRepository)
    repository.get_by_id.side_effect = RuntimeError("Storage unavailable")
    service = CatalogService(repository)
    with pytest.raises(RuntimeError, match="Storage unavailable"):
        service.get_product(1)
    repository.get_by_id.assert_called_once_with(1)


def test_repository_interaction_assertion(laptop):
    repository = Mock(spec=ProductRepository)
    service = CatalogService(repository)
    service.add_product(laptop)
    repository.add.assert_called_once_with(laptop)


def test_repository_mock_rejects_unknown_method():
    repository = Mock(spec_set=ProductRepository)
    with pytest.raises(AttributeError):
        repository.remove_all()


def test_pricing_service_uses_discount_mock_return_value(laptop):
    discount = MagicMock(spec=DiscountService)
    discount.apply.return_value = 27000.0
    pricing = PricingService(discount)

    result = pricing.price_after_discount(laptop)

    assert result == 27000.0
    discount.apply.assert_called_once_with(laptop.price)


def test_pricing_service_propagates_discount_failure(laptop):
    discount = MagicMock(spec=DiscountService)
    discount.apply.side_effect = RuntimeError("Discount service unavailable")
    pricing = PricingService(discount)

    with pytest.raises(RuntimeError, match="Discount service unavailable"):
        pricing.price_after_discount(laptop)

    discount.apply.assert_called_once_with(laptop.price)


def test_pricing_service_rejects_non_product():
    pricing = PricingService(MagicMock(spec=DiscountService))
    with pytest.raises(TypeError, match="Product"):
        pricing.price_after_discount({"price": 100})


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
    client.fetch_stock.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_async_stock_provider_converts_quantity_to_integer():
    client = Mock()
    client.fetch_stock = AsyncMock(return_value={"quantity": "12"})
    provider = AsyncStockProvider(client)
    assert await provider.get_remote_stock(5) == 12
