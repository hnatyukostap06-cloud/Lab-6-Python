import asyncio
import csv
import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from unittest.mock import AsyncMock, Mock, call
from uuid import UUID

import pytest

from application.config import ShopConfig
from application.exporters import export_products
from application.importers import ProductImportError, import_product_batch, import_products
from application.services import Catalog, DiscountPolicy, StockProvider


@pytest.mark.integration
def test_csv_import_search_processing_json_export(tmp_path):
    csv_path = tmp_path / "products.csv"
    csv_path.write_text(
        "sku,name,category,price,quantity\nA1,Phone,Electronics,9999.90,2\nB2,Pen,Stationery,15,20\n",
        encoding="utf-8",
    )
    imported = import_products(csv_path)
    catalog = Catalog(config=ShopConfig(minimum_stock=2))
    for product in imported:
        catalog.add(product)

    assert [p.sku for p in catalog.search("phone")] == ["A1"]
    provider = AsyncMock(spec=StockProvider)
    provider.get_quantity.side_effect = [3, 5]
    refreshed = asyncio.run(catalog.refresh_stock(provider))
    provider.get_quantity.assert_has_awaits([call("A1"), call("B2")])

    processed_catalog = Catalog(config=ShopConfig(minimum_stock=2))
    for product in refreshed:
        processed_catalog.add(product)
    discount = Mock(spec=DiscountPolicy)
    discount.rate_for.return_value = Decimal("0.10")
    assert processed_catalog.discounted_inventory_value(discount) == Decimal("27067.230")

    output = tmp_path / "export.json"
    export_products(processed_catalog.by_category("Electronics"), output)
    assert json.loads(output.read_text(encoding="utf-8")) == [
        {
            "sku": "A1",
            "name": "Phone",
            "category": "Electronics",
            "price": "9999.90",
            "quantity": 3,
        }
    ]


@pytest.mark.integration
def test_malformed_csv_record(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sku,name,category,price,quantity\nA,B,C,not-a-price,2\n", encoding="utf-8")
    with pytest.raises(ProductImportError, match="line 2") as exc_info:
        import_products(path)
    assert isinstance(exc_info.value.__cause__, InvalidOperation)


@pytest.mark.integration
def test_missing_csv_header(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sku,name\nA,B\n", encoding="utf-8")
    with pytest.raises(ProductImportError, match="header"):
        import_products(path)


@pytest.mark.integration
def test_csv_record_with_extra_column_is_rejected(tmp_path):
    path = tmp_path / "extra.csv"
    path.write_text(
        "sku,name,category,price,quantity\nA,Item,Test,10,1,unexpected\n",
        encoding="utf-8",
    )
    with pytest.raises(ProductImportError, match="more columns"):
        import_products(path)


@pytest.mark.integration
def test_malformed_csv_structure_preserves_cause(tmp_path):
    path = tmp_path / "unclosed.csv"
    path.write_text(
        'sku,name,category,price,quantity\nA,"Unclosed,Test,10,1\n',
        encoding="utf-8",
    )
    with pytest.raises(ProductImportError, match="Malformed CSV structure") as exc_info:
        import_products(path)
    assert isinstance(exc_info.value.__cause__, csv.Error)


@pytest.mark.integration
def test_import_empty_csv_returns_empty_list(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("sku,name,category,price,quantity\n", encoding="utf-8")
    assert import_products(path) == []


@pytest.mark.integration
def test_import_batch_metadata_is_deterministic(tmp_path, monkeypatch):
    path = tmp_path / "products.csv"
    path.write_text(
        "sku,name,category,price,quantity\nA1,Phone,Electronics,9.99,2\n",
        encoding="utf-8",
    )
    expected_id = UUID("12345678-1234-5678-1234-567812345678")
    expected_time = datetime(2026, 12, 4, tzinfo=timezone.utc)
    monkeypatch.setattr("application.importers._new_batch_id", lambda: expected_id)
    monkeypatch.setattr("application.importers._utc_now", lambda: expected_time)

    batch = import_product_batch(path)

    assert batch.batch_id == expected_id
    assert batch.imported_at == expected_time
    assert [product.sku for product in batch.products] == ["A1"]


@pytest.mark.integration
def test_import_batch_generates_utc_metadata(tmp_path):
    path = tmp_path / "products.csv"
    path.write_text(
        "sku,name,category,price,quantity\nA1,Phone,Electronics,9.99,2\n",
        encoding="utf-8",
    )

    batch = import_product_batch(path)

    assert isinstance(batch.batch_id, UUID)
    assert batch.imported_at.tzinfo == timezone.utc
    assert [product.sku for product in batch.products] == ["A1"]
