from decimal import Decimal
from unittest.mock import Mock, create_autospec

import pytest

from shop_project.shop.models import Cart
from shop_project.shop.repositories import InMemoryRepository
from shop_project.shop.services import (
    DemoPaymentGateway,
    CheckoutService,
    InventoryService,
    NoDiscount,
    PercentageDiscount,
)
from shop_project.shop.value_objects import Money


def test_no_discount(products):
    total = products[0].price
    assert NoDiscount().apply(total) == total


@pytest.mark.parametrize(
    ("percent", "expected"),
    [(0, Decimal("12000")), (10, Decimal("10800")), (100, Decimal("0"))],
)
def test_percentage_discount(products, percent, expected):
    result = PercentageDiscount(Decimal(str(percent))).apply(products[0].price)
    assert result.amount == pytest.approx(expected)


@pytest.mark.parametrize("percent", [-1, 101])
def test_discount_rejects_out_of_range(percent):
    with pytest.raises(ValueError):
        PercentageDiscount(percent)


def test_inventory_service_register_and_find(products):
    repository = InMemoryRepository()
    service = InventoryService(repository)
    service.register(products[0])
    assert service.find(products[0].id) is products[0]


def test_checkout_uses_gateway_return_value(products):
    gateway = Mock()
    gateway.pay.return_value = "PAY-123"
    notifier = Mock()
    cart = Cart()
    cart.add(products[1], 2)

    result = CheckoutService(gateway, notifier, PercentageDiscount(10)).checkout(
        cart, "buyer@example.com"
    )

    gateway.pay.assert_called_once()
    notifier.send.assert_called_once()
    assert result.payment_reference == "PAY-123"


def test_checkout_gateway_side_effect(products):
    gateway = Mock()
    gateway.pay.side_effect = RuntimeError("Provider unavailable")
    notifier = Mock()
    cart = Cart()
    cart.add(products[0])

    with pytest.raises(RuntimeError, match="Provider unavailable"):
        CheckoutService(gateway, notifier, NoDiscount()).checkout(
            cart, "buyer@example.com"
        )
    notifier.send.assert_not_called()


def test_checkout_rejects_empty_cart():
    gateway = Mock()
    notifier = Mock()
    with pytest.raises(ValueError, match="порожній кошик"):
        CheckoutService(gateway, notifier, NoDiscount()).checkout(
            Cart(), "buyer@example.com"
        )


def test_checkout_gateway_with_autospec(products):
    gateway = create_autospec(DemoPaymentGateway, instance=True)
    gateway.pay.return_value = "PAY-AUTOSPEC"
    notifier = Mock()
    cart = Cart()
    cart.add(products[1])

    result = CheckoutService(
        gateway,
        notifier,
        NoDiscount(),
    ).checkout(cart, "buyer@example.com")

    gateway.pay.assert_called_once()
    assert gateway.pay.call_args.args[0].amount == cart.total.amount
    assert result.payment_reference == "PAY-AUTOSPEC"


def test_money_rejects_currency_mismatch(products):
    total = products[0].price
    with pytest.raises(ValueError, match="різними валютами"):
        total + Money(Decimal("10"), "USD")
