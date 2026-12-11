import json
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st

from shop_project.exporters import export_catalog_json
from shop_project.retry import retry_async
from shop_project.shop.models import Cart, Category, Product
from shop_project.shop.value_objects import Money


@given(
    st.integers(min_value=1, max_value=20),
    st.integers(min_value=1, max_value=20),
)
def test_cart_quantity_property(quantity, extra):
    category = Category(1, "Category")
    product = Product(1, "Property Product", category, Money(Decimal("100")))
    cart = Cart()
    cart.add(product, quantity)
    cart.add(product, extra)
    assert len(cart) == quantity + extra


def test_atomic_export_preserves_existing_output_on_failure(tmp_path, monkeypatch, catalog):
    output = tmp_path / "catalog.json"
    output.write_text("old valid data", encoding="utf-8")

    def fail_write(*args, **kwargs):
        raise OSError("Disk write failed")

    monkeypatch.setattr(
        "shop_project.exporters.Path.write_text",
        fail_write,
    )

    with pytest.raises(OSError, match="Disk write failed"):
        export_catalog_json(catalog, output)

    assert output.read_text(encoding="utf-8") == "old valid data"


def test_atomic_replace_failure_preserves_output_and_removes_temp(
    tmp_path,
    monkeypatch,
    catalog,
):
    output = tmp_path / "catalog.json"
    output.write_text("old valid data", encoding="utf-8")
    temporary = tmp_path / "catalog.json.tmp"

    def fail_replace(self, target):
        raise OSError("Replace failed")

    monkeypatch.setattr("shop_project.exporters.Path.replace", fail_replace)

    with pytest.raises(OSError, match="Replace failed"):
        export_catalog_json(catalog, output)

    assert output.read_text(encoding="utf-8") == "old valid data"
    assert not temporary.exists()


@pytest.mark.asyncio
async def test_retry_async_succeeds_after_transient_failure():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ConnectionError("temporary")
        return "ok"

    assert await retry_async(operation) == "ok"
    assert attempts == 3


@pytest.mark.asyncio
async def test_retry_async_failure_after_all_attempts():
    async def operation():
        raise ConnectionError("permanent")

    with pytest.raises(ConnectionError, match="permanent"):
        await retry_async(operation, attempts=2)


@pytest.mark.asyncio
async def test_retry_async_rejects_zero_attempts():
    async def operation():
        return "never"

    with pytest.raises(ValueError, match="додатною"):
        await retry_async(operation, attempts=0)
