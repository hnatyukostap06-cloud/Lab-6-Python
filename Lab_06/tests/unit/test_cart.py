import pytest

from shop.models import Cart


def test_empty_cart_has_zero_total():
    cart = Cart()
    assert len(cart) == 0
    assert cart.total.amount == 0


def test_cart_length_and_product_membership(cart):
    assert len(cart) == 2
    assert 1 in cart
    assert 2 in cart
    assert 999 not in cart


def test_cart_total(cart):
    assert cart.total.amount == pytest.approx(37_400)


def test_add_default_quantity(laptop):
    cart = Cart()
    cart.add(laptop)
    assert cart.items[0].quantity == 1


@pytest.mark.parametrize("quantity", [0, -1, -100, 1.5, "2"])
def test_invalid_quantity_rejected(laptop, quantity):
    with pytest.raises(ValueError, match="positive"):
        Cart().add(laptop, quantity)


def test_bool_quantity_rejected(laptop):
    with pytest.raises(ValueError, match="positive"):
        Cart().add(laptop, True)


@pytest.mark.parametrize(
    ("product_id", "name"),
    [(0, "Widget"), (-1, "Widget"), (1, "   "), (True, "Widget"), (1.5, "Widget")],
)
def test_invalid_product_data_rejected(product_factory, product_id, name):
    with pytest.raises(ValueError):
        product_factory(product_id=product_id, name=name)


def test_cart_total_keeps_product_currency(product_factory):
    cart = Cart()
    cart.add(product_factory(price=5, currency="USD"), 2)
    assert cart.total == type(cart.total)(10, "USD")
