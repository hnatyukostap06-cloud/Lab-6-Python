import pytest
from shop.models import Product, ProductCatalog
from shop.repositories import ProductRepository


@pytest.fixture
def laptop():
    return Product(1, "Laptop Pro", "Electronics", 30000.0, 4)


@pytest.fixture
def mouse():
    return Product(2, "Wireless Mouse", "Accessories", 800.0, 12)


@pytest.fixture
def catalog(laptop, mouse):
    return ProductCatalog([laptop, mouse])


@pytest.fixture
def repository(laptop, mouse):
    repo = ProductRepository()
    repo.add(laptop)
    repo.add(mouse)
    return repo


@pytest.fixture
def product_factory():
    def create_product(*, product_id=10, name="Test product",
                       category="General", price=100.0, quantity=10):
        return Product(product_id, name, category, price, quantity)
    return create_product
