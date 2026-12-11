import sqlite3


def test_sqlite_catalog_product_flow(tmp_path):
    database = tmp_path / "shop.sqlite"
    connection = sqlite3.connect(database)
    connection.execute(
        "CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    connection.execute(
        "CREATE TABLE products "
        "(id INTEGER PRIMARY KEY, name TEXT NOT NULL, price NUMERIC NOT NULL, "
        "quantity INTEGER NOT NULL, category_id INTEGER NOT NULL)"
    )
    connection.execute("INSERT INTO categories VALUES (?, ?)", (1, "Електроніка"))
    connection.execute(
        "INSERT INTO products VALUES (?, ?, ?, ?, ?)",
        (1, "Phone", 12000, 4, 1),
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

    assert row == ("Phone", 12000, 4, "Електроніка")
    connection.close()
