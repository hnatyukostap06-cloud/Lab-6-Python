import pytest
from shop.repositories import ProductRepository


def test_repository_returns_all_products(laptop, mouse):
    repository = ProductRepository()
    repository.add(laptop)
    repository.add(mouse)
    assert repository.all() == [laptop, mouse]


def test_repository_all_is_empty_initially():
    assert ProductRepository().all() == []


def test_repository_rejects_duplicate_product(laptop):
    repository = ProductRepository()
    repository.add(laptop)
    with pytest.raises(ValueError, match="already exists"):
        repository.add(laptop)
