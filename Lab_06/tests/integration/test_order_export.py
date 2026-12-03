import json
from unittest.mock import Mock

import pytest

from shop.exporters import export_order
from shop.models import Cart
from shop.protocols import Notifier, PaymentGateway
from shop.services import CheckoutService


@pytest.mark.integration
def test_checkout_to_json_export(tmp_path, cart):
    gateway = Mock(spec=PaymentGateway)
    gateway.pay.return_value = "PAY-100"
    notifier = Mock(spec=Notifier)
    payment_id = CheckoutService(gateway, notifier).checkout("anna@example.com", cart)
    output = tmp_path / "order.json"
    export_order({"payment_id": payment_id, "total": cart.total.amount}, output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["payment_id"] == "PAY-100"
    assert data["total"] == pytest.approx(37_400)


@pytest.mark.integration
def test_cart_discount_and_export_pipeline(tmp_path, cart):
    from shop.services import PercentageDiscount

    discounted = PercentageDiscount(10).apply(cart.total)
    output = tmp_path / "discounted.json"
    export_order({"total": discounted.amount, "currency": discounted.currency}, output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data == {"total": pytest.approx(33_660), "currency": "UAH"}


@pytest.mark.integration
def test_cart_items_export_pipeline(tmp_path, laptop):
    cart = Cart()
    cart.add(laptop, 2)
    output = tmp_path / "items.json"
    export_order(
        {"items": [{"name": item.product.name, "quantity": item.quantity,
                    "total": item.total.amount} for item in cart.items]},
        output,
    )
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["items"] == [{"name": "Laptop", "quantity": 2, "total": 70_000}]
