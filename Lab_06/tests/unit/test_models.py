from decimal import Decimal

from application.models import Product


def test_product_creation(product_factory):
    product = product_factory(sku="X1", name="Lamp", category="Home", price="25.50", quantity=3)
    assert product.price == Decimal("25.50")
    assert product.quantity == 3
