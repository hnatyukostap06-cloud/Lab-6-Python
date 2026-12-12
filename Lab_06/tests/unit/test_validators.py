from decimal import Decimal

import pytest

from shop.models import Category, Product
from shop.value_objects import Money


def test_category_validator_rejects_empty_name():
    with pytest.raises(ValueError):
        Category(1, "")


def test_product_validator_rejects_empty_name():
    category = Category(1, "Електроніка")
    with pytest.raises(ValueError):
        Product(1, "", category, Money(Decimal("100")))


@pytest.mark.parametrize(
    "quantity",
    [
        pytest.param(-1, id="negative"),
        pytest.param(-100, id="large-negative"),
    ],
)
def test_money_quantity_validator(quantity):
    with pytest.raises(ValueError):
        Money(Decimal("100")) * quantity


def test_money_zero_quantity_is_boundary():
    assert (Money(Decimal("100")) * 0).amount == Decimal("0")
