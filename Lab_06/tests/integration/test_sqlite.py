import sqlite3
from decimal import Decimal

import pytest

from shop.models import Category, InventoryItem, Product
from shop.value_objects import Money


@pytest.mark.integration
def test_sqlite_catalog_product_flow(tmp_path):
    database = tmp_path / "shop.sqlite"
    category = Category(1, "Електроніка")
    product = Product(
        1,
        "Phone",
        category,
        Money(Decimal("12000")),
        "Smartphone",
    )
    inventory = InventoryItem(product, 4)

    connection = sqlite3.connect(database)
    connection.execute(
        "CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    connection.execute(
        "CREATE TABLE products "
        "(id INTEGER PRIMARY KEY, name TEXT NOT NULL, price NUMERIC NOT NULL, "
        "quantity INTEGER NOT NULL, category_id INTEGER NOT NULL)"
    )
    connection.execute(
        "INSERT INTO categories VALUES (?, ?)",
        (category.id, category.name),
    )
    connection.execute(
        "INSERT INTO products VALUES (?, ?, ?, ?, ?)",
        (
            product.id,
            product.name,
            float(product.price.amount),
            inventory.quantity,
            category.id,
        ),
    )
    connection.commit()

    row = connection.execute(
        """
        SELECT p.name, p.price, p.quantity, c.name
        FROM products p
        JOIN categories c ON c.id = p.category_id
        WHERE p.id = ?
        """,
        (1,),
    ).fetchone()

    assert row is not None
    restored_category = Category(category.id, row[3])
    restored_product = Product(
        1,
        row[0],
        restored_category,
        Money(Decimal(str(row[1])), "UAH"),
        "",
    )
    restored_inventory = InventoryItem(restored_product, row[2])

    assert restored_category.name == "Електроніка"
    assert restored_inventory.product.name == "Phone"
    expected_value = restored_inventory.product.price * restored_inventory.quantity
    assert expected_value.amount == Decimal("48000")
    connection.close()
