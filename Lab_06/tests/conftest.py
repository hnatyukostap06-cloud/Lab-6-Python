import pytest

from shop.models import Cart, Product
from shop.value_objects import Money


@pytest.fixture
def laptop() -> Product:
    return Product(1, "Laptop", Money(35_000))


@pytest.fixture
def mouse() -> Product:
    return Product(2, "Mouse", Money(1_200))


@pytest.fixture
def cart(laptop: Product, mouse: Product) -> Cart:
    result = Cart()
    result.add(laptop)
    result.add(mouse, 2)
    return result


@pytest.fixture
def product_factory():
    def create_product(*, product_id=10, name="Accessory", price=250, currency="UAH"):
        return Product(product_id, name, Money(price, currency))
    return create_product
