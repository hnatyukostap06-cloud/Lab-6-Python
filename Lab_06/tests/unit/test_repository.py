import pytest

from shop_project.shop.repositories import InMemoryRepository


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
