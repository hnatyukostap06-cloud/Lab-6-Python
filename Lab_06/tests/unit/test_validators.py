from decimal import Decimal

import pytest
from hypothesis import given, strategies as st

from application.models import Product


@pytest.mark.parametrize(
    "field,value",
    [("sku", " "), ("name", ""), ("category", " "), ("name", None)],
    ids=["blank-sku", "empty-name", "blank-category", "non-string-name"],
)
def test_required_text_fields_rejected(field, value):
    values = dict(sku="X1", name="Lamp", category="Home", price=10, quantity=1)
    values[field] = value
    with pytest.raises(ValueError):
        Product(**values)


@pytest.mark.parametrize(
    "price",
    [0, -0.01, "NaN", "Infinity", "not-a-price", True],
    ids=["zero", "negative", "nan", "infinity", "not-numeric", "boolean"],
)
def test_invalid_price_rejected(price):
    with pytest.raises(ValueError, match="positive finite"):
        Product("X", "Item", "Cat", price, 1)


@pytest.mark.parametrize("quantity", [-1, 1.5, True, "1", None])
def test_invalid_quantity_rejected(quantity):
    with pytest.raises(ValueError, match="non-negative integer"):
        Product("X", "Item", "Cat", 1, quantity)


def test_smallest_positive_price_is_valid_boundary():
    assert Product("X", "Item", "Cat", "0.01", 1).price == Decimal("0.01")


def test_zero_quantity_is_valid_boundary():
    assert Product("X", "Item", "Cat", 1, 0).quantity == 0


@given(
    st.decimals(
        min_value=Decimal("0.01"),
        max_value=Decimal("1000000.00"),
        places=2,
        allow_nan=False,
        allow_infinity=False,
    )
)
def test_product_accepts_positive_finite_price_property(price):
    product = Product("PROPERTY", "Generated", "Test", price, 0)

    assert product.price == price
    assert product.price.is_finite()


@given(
    st.decimals(
        max_value=Decimal("0"),
        places=2,
        allow_nan=False,
        allow_infinity=False,
    )
)
def test_product_rejects_nonpositive_price_property(price):
    with pytest.raises(ValueError, match="positive finite"):
        Product("PROPERTY", "Generated", "Test", price, 0)
