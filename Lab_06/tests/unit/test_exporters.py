import json
from decimal import Decimal

import pytest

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


def test_export_failure_preserves_previous_file_and_cleans_temporary_output(tmp_path, monkeypatch):
    product = Product("A1", "Phone", "Electronics", Decimal("9.99"), 2)
    output = tmp_path / "products.json"
    output.write_text("old valid data", encoding="utf-8")

    def fail_replace(source, destination):
        raise OSError("replacement failed")

    monkeypatch.setattr("application.exporters.os.replace", fail_replace)
    with pytest.raises(OSError, match="replacement failed"):
        export_products([product], output)

    assert output.read_text(encoding="utf-8") == "old valid data"
    assert list(tmp_path.glob(".products.json.*.tmp")) == []


def test_temporary_file_creation_failure_preserves_previous_file(tmp_path, monkeypatch):
    output = tmp_path / "products.json"
    output.write_text("old valid data", encoding="utf-8")

    def fail_create(*args, **kwargs):
        raise OSError("temporary file creation failed")

    monkeypatch.setattr("application.exporters.tempfile.NamedTemporaryFile", fail_create)
    with pytest.raises(OSError, match="temporary file creation failed"):
        export_products([], output)

    assert output.read_text(encoding="utf-8") == "old valid data"
