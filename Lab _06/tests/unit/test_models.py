import pytest
from shop.models import Product, ProductCatalog


def test_product_creation(laptop):
    assert laptop.name == "Laptop Pro"
    assert laptop.price == 30000.0


@pytest.mark.parametrize("price", [0, 0.01, 100, 99999.99])
def test_product_accepts_valid_prices(product_factory, price):
    assert product_factory(price=price).price == pytest.approx(price)


@pytest.mark.parametrize("quantity", [0, 1, 100])
def test_product_accepts_valid_quantities(product_factory, quantity):
    assert product_factory(quantity=quantity).quantity == quantity


@pytest.mark.parametrize("price", [-0.01, -100])
def test_product_rejects_negative_price(product_factory, price):
    with pytest.raises(ValueError, match="Price"):
        product_factory(price=price)


@pytest.mark.parametrize("quantity", [-1, -50])
def test_product_rejects_negative_quantity(product_factory, quantity):
    with pytest.raises(ValueError, match="Quantity"):
        product_factory(quantity=quantity)


def test_product_rejects_empty_name(product_factory):
    with pytest.raises(ValueError, match="name"):
        product_factory(name="   ")


def test_product_rejects_nonpositive_id(product_factory):
    with pytest.raises(ValueError, match="ID"):
        product_factory(product_id=0)


def test_product_stock_value(laptop):
    assert laptop.stock_value == pytest.approx(120000.0)


def test_catalog_adds_product(catalog, product_factory):
    product = product_factory(product_id=3)
    catalog.add(product)
    assert catalog.find_by_id(3) == product


def test_catalog_rejects_duplicate_id(catalog, laptop):
    with pytest.raises(ValueError, match="already exists"):
        catalog.add(laptop)


def test_catalog_search_is_case_insensitive(catalog):
    assert [p.product_id for p in catalog.search("LAPTOP")] == [1]


def test_catalog_empty_search_returns_empty(catalog):
    assert catalog.search("   ") == []


def test_catalog_filters_by_category(catalog):
    assert [p.product_id for p in catalog.filter_by_category("electronics")] == [1]


def test_catalog_inventory_value(catalog):
    assert catalog.inventory_value == pytest.approx(129600.0)


def test_catalog_most_expensive(catalog, laptop):
    assert catalog.most_expensive == laptop


def test_empty_catalog_properties():
    catalog = ProductCatalog()
    assert catalog.inventory_value == 0
    assert catalog.most_expensive is None
    assert catalog.search("anything") == []


def test_product_rejects_empty_category(product_factory):
    with pytest.raises(ValueError, match="category"):
        product_factory(category="   ")
