import pytest

from shop_project.shop.models import Cart
from shop_project.shop.repositories import InMemoryRepository
from shop_project.shop.services import InventoryService


def test_repository_add_get_remove(product_repository, products):
    assert product_repository.get(products[0].id) is products[0]
    assert product_repository.remove(products[0].id) is True
    assert product_repository.get(products[0].id) is None


def test_repository_all_returns_copy(product_repository):
    items = product_repository.all()
    items.clear()
    assert len(product_repository.all()) == 3


def test_repository_rejects_duplicate(product_repository, products):
    with pytest.raises(ValueError):
        product_repository.add(products[0])


class FakeProductRepository:
    def __init__(self):
        self.items = {}

    def add(self, item):
        self.items[item.id] = item

    def get(self, item_id):
        return self.items.get(item_id)

    def all(self):
        return list(self.items.values())

    def remove(self, item_id):
        return self.items.pop(item_id, None) is not None


def test_fake_repository_supports_inventory_state(product_factory):
    fake = FakeProductRepository()
    service = InventoryService(fake)
    product = product_factory()

    service.register(product)

    assert fake.items[product.id] is product
    assert service.find(product.id) is product
