import json
from decimal import Decimal

import pytest

from shop.config import StockConfig
from shop.config import stock_config_from_env
from shop.exceptions import MalformedProductRecordError
from shop.exporters import export_catalog_json
from shop.importers import import_products_csv
from shop.value_objects import Money


def test_stock_config_boundary():
    config = StockConfig(5)
    assert config.is_low_stock(4) is True
    assert config.is_low_stock(5) is False


def test_stock_config_rejects_negative():
    with pytest.raises(ValueError):
        StockConfig(-1)


def test_money_rejects_negative_amount():
    with pytest.raises(ValueError):
        Money(Decimal("-1"))


def test_money_rejects_invalid_currency():
    with pytest.raises(ValueError):
        Money(Decimal("10"), "US")


def test_csv_import(tmp_path):
    csv_path = tmp_path / "products.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        "1,Phone,1,Електроніка,12000,UAH,8,Test\n",
        encoding="utf-8",
    )
    records = import_products_csv(csv_path)
    assert records[0]["price"] == Decimal("12000")
    assert records[0]["quantity"] == 8


def test_malformed_csv_raises_custom_exception(tmp_path):
    csv_path = tmp_path / "bad.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity\n"
        "x,Bad,1,Електроніка,-5,UAH,-2\n",
        encoding="utf-8",
    )
    with pytest.raises(MalformedProductRecordError):
        import_products_csv(csv_path)


def test_malformed_csv_exception_preserves_parse_cause(tmp_path):
    csv_path = tmp_path / "bad_parse.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        "not-int,Bad,1,Електроніка,100,UAH,2,Test\n",
        encoding="utf-8",
    )
    with pytest.raises(MalformedProductRecordError) as exc_info:
        import_products_csv(csv_path)
    assert exc_info.value.__cause__ is not None


@pytest.mark.parametrize(
    ("price", "currency"),
    [("NaN", "UAH"), ("1200", "US"), ("1200", "12X")],
)
def test_malformed_numeric_or_currency_record(tmp_path, price, currency):
    csv_path = tmp_path / "bad_values.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        f"1,Phone,1,Електроніка,{price},{currency},2,Test\n",
        encoding="utf-8",
    )
    with pytest.raises(MalformedProductRecordError):
        import_products_csv(csv_path)


def test_missing_csv_headers_raise_custom_exception(tmp_path):
    csv_path = tmp_path / "missing.csv"
    csv_path.write_text("id,name\n1,Phone\n", encoding="utf-8")
    with pytest.raises(MalformedProductRecordError):
        import_products_csv(csv_path)


@pytest.mark.parametrize(
    ("record_id", "category_id", "quantity", "price"),
    [(0, 1, 2, "100"), (1, 0, 2, "100"), (1, 1, -1, "100"), (1, 1, 2, "-1")],
)
def test_invalid_csv_domain_values_raise_custom_exception(
    tmp_path,
    record_id,
    category_id,
    quantity,
    price,
):
    csv_path = tmp_path / "invalid_values.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        f"{record_id},Phone,{category_id},Електроніка,{price},UAH,{quantity},Test\n",
        encoding="utf-8",
    )
    with pytest.raises(MalformedProductRecordError):
        import_products_csv(csv_path)


@pytest.mark.parametrize(
    ("name", "category_name"),
    [("", "Електроніка"), ("Phone", "")],
)
def test_empty_csv_name_fields_raise_custom_exception(
    tmp_path,
    name,
    category_name,
):
    csv_path = tmp_path / "empty_name.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        f"1,{name},1,{category_name},1200,UAH,2,Test\n",
        encoding="utf-8",
    )
    with pytest.raises(MalformedProductRecordError):
        import_products_csv(csv_path)


def test_json_export(tmp_path, catalog):
    output = tmp_path / "catalog.json"
    export_catalog_json(catalog, output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert data[0]["currency"] == "UAH"


def test_csv_file_missing_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        import_products_csv(tmp_path / "missing.csv")


def test_minimum_stock_configuration_is_read_from_env(monkeypatch):
    monkeypatch.setenv("MINIMUM_STOCK", "7")
    assert stock_config_from_env().minimum_quantity == 7


def test_missing_stock_configuration_uses_default(monkeypatch):
    monkeypatch.delenv("MINIMUM_STOCK", raising=False)
    assert stock_config_from_env().minimum_quantity == 5


def test_invalid_stock_configuration_raises(monkeypatch):
    monkeypatch.setenv("MINIMUM_STOCK", "not-a-number")
    with pytest.raises(ValueError, match="цілим невід'ємним числом"):
        stock_config_from_env()
