from decimal import Decimal
from unittest.mock import AsyncMock, Mock

import pytest

from shop_project.config import StockConfig
from shop_project.pipeline import import_process_export
from shop_project.shop.models import InventoryItem, StoreCatalog
from shop_project.shop.repositories import InMemoryRepository
from shop_project.shop.services import InventoryService


@pytest.mark.asyncio
async def test_async_provider_import_processing_export(tmp_path):
    provider = Mock()
    provider.fetch = AsyncMock(
        return_value=[
            {
                "id": 1,
                "name": "Phone",
                "category_id": 1,
                "category_name": "Електроніка",
                "price": Decimal("12000"),
                "currency": "UAH",
                "quantity": 4,
                "description": "Smartphone",
            }
        ]
    )
    output = tmp_path / "result.json"

    catalog = await import_process_export(provider, output)

    provider.fetch.assert_awaited_once()
    assert len(catalog) == 1
    assert output.exists()


@pytest.mark.asyncio
async def test_async_provider_failure_has_side_effect(tmp_path):
    provider = Mock()
    provider.fetch = AsyncMock(side_effect=ConnectionError("Provider unavailable"))

    with pytest.raises(ConnectionError, match="Provider unavailable"):
        await import_process_export(provider, tmp_path / "result.json")


def test_csv_repository_catalog_stock_integration(tmp_path, monkeypatch):
    import shop_project.importers as importers
    from shop_project.shop.models import Category, Product
    from shop_project.shop.value_objects import Money

    records = [
        {
            "id": 1,
            "name": "Phone",
            "category_id": 1,
            "category_name": "Електроніка",
            "price": Decimal("12000"),
            "currency": "UAH",
            "quantity": 4,
            "description": "Smartphone",
        },
        {
            "id": 2,
            "name": "Mouse",
            "category_id": 1,
            "category_name": "Електроніка",
            "price": Decimal("900"),
            "currency": "UAH",
            "quantity": 8,
            "description": "Wireless",
        },
    ]
    monkeypatch.setattr(importers, "import_products_csv", lambda path: records)

    imported = importers.import_products_csv(tmp_path / "products.csv")
    catalog = StoreCatalog()
    repository = InMemoryRepository()
    inventory = []
    for record in imported:
        category = Category(record["category_id"], record["category_name"])
        product = Product(
            record["id"],
            record["name"],
            category,
            Money(record["price"], record["currency"]),
            record["description"],
        )
        catalog.add(product)
        repository.add(product)
        inventory.append(InventoryItem(product, record["quantity"]))

    config = StockConfig(5)
    low_stock = [item.product.name for item in inventory if config.is_low_stock(item.quantity)]

    assert repository.all() == list(catalog)
    assert low_stock == ["Phone"]
