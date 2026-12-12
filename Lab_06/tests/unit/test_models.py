from decimal import Decimal

import pytest

from shop.models import Cart, CartItem, Category, InventoryItem, Product, StoreCatalog
from shop.value_objects import Money


def test_category_is_created(electronics):
    assert electronics.id == 1
    assert electronics.name == "Електроніка"


def test_category_rejects_empty_name():
    with pytest.raises(ValueError):
        Category(1, " ")


def test_category_rejects_non_positive_id():
    with pytest.raises(ValueError):
        Category(0, "Електроніка")


def test_product_rejects_empty_name(electronics):
    with pytest.raises(ValueError):
        Product(1, "", electronics, Money(Decimal("10")))


def test_inventory_rejects_negative_quantity(products):
    with pytest.raises(ValueError):
        InventoryItem(products[0], -1)


def test_inventory_quantity_setter_rejects_negative(products):
    item = InventoryItem(products[0], 5)
    with pytest.raises(ValueError):
        item.quantity = -1


def test_product_price_can_be_set_to_zero(electronics):
    product = Product(1, "Free sample", electronics, Money(Decimal("10")))
    product.price = Money(Decimal("0"))
    assert product.price.amount == Decimal("0")


def test_product_price_rejects_non_money_value(electronics):
    product = Product(1, "Phone", electronics, Money(Decimal("10")))
    with pytest.raises(TypeError, match="об'єктом Money"):
        product.price = 10


@pytest.mark.parametrize(
    "quantity",
    [pytest.param(0, id="zero"), pytest.param(-1, id="negative-one"), pytest.param(-20, id="large-negative")],
)
def test_inventory_rejects_invalid_restock(products, quantity):
    item = InventoryItem(products[0], 5)
    with pytest.raises(ValueError):
        item.restock(quantity)


def test_inventory_take_updates_quantity(products):
    item = InventoryItem(products[0], 5)
    item.take(2)
    assert item.quantity == 3


@pytest.mark.parametrize("quantity", [0, -1, 6])
def test_inventory_take_rejects_invalid_quantity(products, quantity):
    item = InventoryItem(products[0], 5)
    with pytest.raises(ValueError):
        item.take(quantity)


def test_stock_value_is_calculated(products):
    item = InventoryItem(products[1], 3)
    assert item.stock_value == Money(Decimal("2700"))


def test_cart_merges_identical_products(products):
    cart = Cart()
    cart.add(products[0])
    cart.add(products[0], 2)
    assert len(cart) == 3
    assert cart.items[0].quantity == 3


def test_cart_rejects_invalid_quantity(products):
    with pytest.raises(ValueError):
        Cart().add(products[0], 0)


def test_cart_remove_product(products):
    cart = Cart()
    cart.add(products[0])
    assert cart.remove(products[0].id) is True
    assert len(cart) == 0


def test_cart_total_uses_approx(products):
    cart = Cart()
    cart.add(products[0], 2)
    assert cart.total.amount == pytest.approx(Decimal("24000"))


def test_catalog_add_and_get(catalog, products):
    assert catalog.get(products[0].id) is products[0]


def test_catalog_rejects_duplicate(catalog, products):
    with pytest.raises(ValueError):
        catalog.add(products[0])


def test_catalog_search_is_case_insensitive(catalog):
    assert [p.name for p in catalog.search("PHONE")] == ["Phone One"]


def test_catalog_filter_by_category(catalog, electronics):
    assert len(catalog.by_category(electronics)) == 3


def test_empty_catalog_boundaries():
    catalog = StoreCatalog()
    assert len(catalog) == 0
    assert catalog.most_expensive() is None
    assert catalog.search("phone") == []


def test_catalog_most_expensive(catalog):
    assert catalog.most_expensive().name == "Laptop Pro"


def test_catalog_search_without_match(catalog):
    assert catalog.search("does-not-exist") == []


def test_cart_remove_missing_product(catalog, products):
    cart = Cart()
    cart.add(products[0])
    assert cart.remove(999) is False
    assert len(cart) == 1


def test_cart_contains_only_int_product_id(products):
    cart = Cart()
    cart.add(products[0])
    assert products[0].id in cart
    assert "1" not in cart


def test_fixture_factory_creates_independent_products(product_factory):
    first = product_factory(product_id=101, name="First")
    second = product_factory(product_id=102, name="Second")

    assert first.id != second.id
    assert first.name == "First"
    assert second.name == "Second"


def test_repeated_cart_operation_is_a_deterministic_state_transition(products):
    cart = Cart()

    cart.add(products[0])
    cart.add(products[0])
    cart.remove(products[0].id)

    assert len(cart) == 0
    assert cart.items == ()


@pytest.mark.slow
def test_inventory_maximum_stock_boundary_and_recovery(products):
    item = InventoryItem(products[0], 5)
    item.take(5)

    assert item.quantity == 0
    item.restock(5)
    assert item.quantity == 5
