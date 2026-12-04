import json
from decimal import Decimal

from application.exporters import export_products
from application.models import Product


def test_export_products_writes_product_data_as_json(tmp_path):
    product = Product("A1", "Phone", "Electronics", Decimal("9.99"), 2)
    output = tmp_path / "products.json"

    export_products([product], output)

    assert json.loads(output.read_text(encoding="utf-8")) == [
        {
            "sku": "A1",
            "name": "Phone",
            "category": "Electronics",
            "price": "9.99",
            "quantity": 2,
        }
    ]


def test_export_products_writes_empty_collection(tmp_path):
    output = tmp_path / "empty.json"

    export_products([], output)

    assert json.loads(output.read_text(encoding="utf-8")) == []
