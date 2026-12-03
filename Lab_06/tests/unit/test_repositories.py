from shop.repositories import InMemoryProductRepository


def test_fake_repository_add_and_get(laptop):
    repository = InMemoryProductRepository()
    repository.add(laptop)

    assert repository.get(laptop.product_id) == laptop


def test_fake_repository_returns_none_for_missing_product():
    repository = InMemoryProductRepository()

    assert repository.get(404) is None


def test_fake_repository_replaces_product_with_same_id(product_factory):
    repository = InMemoryProductRepository()
    original = product_factory(product_id=5, name="Old")
    replacement = product_factory(product_id=5, name="New")
    repository.add(original)
    repository.add(replacement)

    assert repository.get(5) == replacement
