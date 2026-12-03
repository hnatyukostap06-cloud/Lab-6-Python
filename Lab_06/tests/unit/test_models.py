from decimal import Decimal

import pytest

from shop.models import Product


def test_product_creation():
    product = Product("X1", "Lamp", "Home", "25.50", 3)
    assert product.price == Decimal("25.50")
    assert product.quantity == 3


@pytest.mark.parametrize("field,value", [("sku", " "), ("name", ""), ("category", " ")])
def test_required_text_fields_rejected(field, value):
    values = dict(sku="X1", name="Lamp", category="Home", price=10, quantity=1)
    values[field] = value
    with pytest.raises(ValueError):
        Product(**values)


@pytest.mark.parametrize("price", [0, -0.01, "NaN", "Infinity"])
def test_invalid_price_rejected(price):
    with pytest.raises(ValueError, match="positive finite"):
        Product("X", "Item", "Cat", price, 1)


@pytest.mark.parametrize("quantity", [-1, 1.5, True])
def test_invalid_quantity_rejected(quantity):
    with pytest.raises(ValueError, match="non-negative integer"):
        Product("X", "Item", "Cat", 1, quantity)


def test_zero_quantity_is_valid_boundary():
    assert Product("X", "Item", "Cat", 1, 0).quantity == 0
