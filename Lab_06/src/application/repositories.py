"""Repository abstractions and in-memory implementation."""

import sqlite3
from decimal import Decimal
from pathlib import Path
from typing import Protocol

from .models import Product


class ProductRepository(Protocol):
    def add(self, product: Product) -> None: ...
    def get(self, sku: str) -> Product | None: ...
    def all(self) -> list[Product]: ...


class InMemoryProductRepository:
    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def add(self, product: Product) -> None:
        if product.sku in self._products:
            raise ValueError(f"Duplicate SKU: {product.sku}")
        self._products[product.sku] = product

    def get(self, sku: str) -> Product | None:
        return self._products.get(sku)

    def all(self) -> list[Product]:
        return list(self._products.values())


class SQLiteProductRepository:
    """SQLite-backed repository intended for local persistence and integration use."""

    def __init__(self, path: str | Path) -> None:
        self._connection = sqlite3.connect(str(path))
        self._connection.row_factory = sqlite3.Row
        try:
            with self._connection:
                self._connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS products (
                        sku TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        category TEXT NOT NULL,
                        price TEXT NOT NULL,
                        quantity INTEGER NOT NULL
                    )
                    """
                )
        except sqlite3.Error:
            self._connection.close()
            raise

    def add(self, product: Product) -> None:
        try:
            with self._connection:
                self._connection.execute(
                    """
                    INSERT INTO products (sku, name, category, price, quantity)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        product.sku,
                        product.name,
                        product.category,
                        str(product.price),
                        product.quantity,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Duplicate SKU: {product.sku}") from exc

    def get(self, sku: str) -> Product | None:
        row = self._connection.execute(
            "SELECT sku, name, category, price, quantity FROM products WHERE sku = ?",
            (sku,),
        ).fetchone()
        return self._to_product(row) if row is not None else None

    def all(self) -> list[Product]:
        rows = self._connection.execute(
            "SELECT sku, name, category, price, quantity FROM products ORDER BY rowid"
        ).fetchall()
        return [self._to_product(row) for row in rows]

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "SQLiteProductRepository":
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> bool:
        self.close()
        return False

    @staticmethod
    def _to_product(row: sqlite3.Row) -> Product:
        return Product(
            sku=row["sku"],
            name=row["name"],
            category=row["category"],
            price=Decimal(row["price"]),
            quantity=row["quantity"],
        )
