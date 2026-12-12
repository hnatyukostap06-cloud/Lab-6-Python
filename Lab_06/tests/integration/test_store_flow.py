from decimal import Decimal
from unittest.mock import AsyncMock, Mock

import pytest

from shop.config import StockConfig
from shop.pipeline import import_process_export
from shop.models import InventoryItem


@pytest.mark.asyncio
@pytest.mark.integration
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
@pytest.mark.integration
async def test_async_provider_failure_has_side_effect(tmp_path):
    provider = Mock()
    provider.fetch = AsyncMock(side_effect=ConnectionError("Provider unavailable"))

    with pytest.raises(ConnectionError, match="Provider unavailable"):
        await import_process_export(provider, tmp_path / "result.json")


@pytest.mark.asyncio
@pytest.mark.integration
async def test_async_provider_empty_result_creates_empty_catalog(tmp_path):
    provider = Mock()
    provider.fetch = AsyncMock(return_value=[])
    output = tmp_path / "empty.json"

    catalog = await import_process_export(provider, output)

    assert len(catalog) == 0
    assert output.exists()


@pytest.mark.integration
def test_csv_repository_catalog_stock_export_integration(tmp_path):
    from shop.exporters import export_catalog_json
    from shop.importers import import_products_csv
    from shop.models import Category, Product, StoreCatalog
    from shop.repositories import InMemoryRepository
    from shop.config import StockConfig
    from shop.value_objects import Money

    csv_path = tmp_path / "products.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        "1,Phone,1,Електроніка,12000,UAH,4,Smartphone\n"
        "2,Mouse,1,Електроніка,900,UAH,8,Wireless\n",
        encoding="utf-8",
    )

    imported = import_products_csv(csv_path)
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
    output = tmp_path / "catalog.json"
    export_catalog_json(catalog, output)

    assert repository.all() == list(catalog)
    assert low_stock == ["Phone"]
    assert output.exists()
    assert "Phone" in output.read_text(encoding="utf-8")
