import json

import pytest

from shop.exporters import export_products
from shop.importers import ProductImportError, import_products
from shop.services import Catalog, ShopConfig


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
    assert catalog.inventory_value() == imported[0].price * 2 + imported[1].price * 20
    output = tmp_path / "export.json"
    export_products(catalog.by_category("Electronics"), output)
    assert json.loads(output.read_text(encoding="utf-8"))[0]["sku"] == "A1"


def test_malformed_csv_record(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sku,name,category,price,quantity\nA,B,C,not-a-price,2\n", encoding="utf-8")
    with pytest.raises(ProductImportError, match="line 2"):
        import_products(path)


def test_missing_csv_header(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sku,name\nA,B\n", encoding="utf-8")
    with pytest.raises(ProductImportError, match="header"):
        import_products(path)


def test_import_empty_csv_returns_empty_list(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("sku,name,category,price,quantity\n", encoding="utf-8")
    assert import_products(path) == []
