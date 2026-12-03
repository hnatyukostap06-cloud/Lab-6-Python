from unittest.mock import Mock

import pytest

from shop.protocols import Notifier, PaymentGateway
from shop.models import Cart
from shop.services import CheckoutService, PaymentError


def test_checkout_success(cart):
    gateway = Mock(spec=PaymentGateway)
    gateway.pay.return_value = "PAY-001"
    notifier = Mock(spec=Notifier)
    service = CheckoutService(gateway, notifier)

    result = service.checkout("anna@example.com", cart)

    assert result == "PAY-001"
    gateway.pay.assert_called_once_with(cart.total)
    notifier.send.assert_called_once_with(
        "anna@example.com", "Payment successful: PAY-001"
    )


def test_checkout_payment_failure_does_not_notify(cart):
    gateway = Mock(spec=PaymentGateway)
    gateway.pay.side_effect = PaymentError("Unavailable")
    notifier = Mock(spec=Notifier)

    with pytest.raises(PaymentError, match="Unavailable"):
        CheckoutService(gateway, notifier).checkout("anna@example.com", cart)
    notifier.send.assert_not_called()


def test_empty_cart_checkout_does_not_call_dependencies():
    gateway = Mock(spec=PaymentGateway)
    notifier = Mock(spec=Notifier)
    with pytest.raises(ValueError, match="empty"):
        CheckoutService(gateway, notifier).checkout("anna@example.com", Cart())
    gateway.pay.assert_not_called()
    notifier.send.assert_not_called()


@pytest.mark.parametrize("email", ["", "not-an-email"])
def test_invalid_email_rejected_before_payment(cart, email):
    gateway = Mock(spec=PaymentGateway)
    notifier = Mock(spec=Notifier)
    with pytest.raises(ValueError, match="email"):
        CheckoutService(gateway, notifier).checkout(email, cart)
    gateway.pay.assert_not_called()
