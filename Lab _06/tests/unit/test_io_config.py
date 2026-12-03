import json
import pytest
from shop.importers import import_products
from shop.exporters import export_products
from shop.exceptions import ProductImportError
from shop.config import load_config


def test_csv_import_reads_products(tmp_path):
    source = tmp_path / "products.csv"
    source.write_text(
        "product_id,name,category,price,quantity\n"
        "1,Laptop,Electronics,25000,3\n"
        "2,Mouse,Accessories,500,10\n",
        encoding="utf-8",
    )
    products = import_products(source)
    assert len(products) == 2
    assert products[0].name == "Laptop"
    assert products[1].quantity == 10


def test_csv_import_rejects_malformed_record(tmp_path):
    source = tmp_path / "bad.csv"
    source.write_text(
        "product_id,name,category,price,quantity\n"
        "abc,Laptop,Electronics,25000,3\n",
        encoding="utf-8",
    )
    with pytest.raises(ProductImportError, match="line 2") as exc_info:
        import_products(source)
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_csv_import_rejects_missing_header(tmp_path):
    source = tmp_path / "wrong.csv"
    source.write_text("id,title\n1,Mouse\n", encoding="utf-8")
    with pytest.raises(ProductImportError, match="header"):
        import_products(source)


def test_csv_import_missing_file(tmp_path):
    with pytest.raises(ProductImportError, match="Cannot read"):
        import_products(tmp_path / "missing.csv")


def test_json_export_creates_valid_file(tmp_path, laptop):
    output = tmp_path / "products.json"
    export_products([laptop], output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data[0]["name"] == "Laptop Pro"
    assert data[0]["stock_value"] == 120000.0


def test_config_reads_environment(monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", "8")
    assert load_config().minimum_stock == 8


def test_config_uses_default(monkeypatch):
    monkeypatch.delenv("SHOP_MINIMUM_STOCK", raising=False)
    assert load_config().minimum_stock == 5


def test_config_rejects_non_integer(monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", "many")
    with pytest.raises(ValueError, match="integer"):
        load_config()
