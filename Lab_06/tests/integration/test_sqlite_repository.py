import sqlite3
from decimal import Decimal

import pytest

from application.models import Product
from application.repositories import SQLiteProductRepository


@pytest.mark.integration
def test_sqlite_repository_persists_products_and_rejects_duplicate(tmp_path):
    database = tmp_path / "products.sqlite"
    product = Product("A1", "Phone", "Electronics", Decimal("9.99"), 2)
    repository = SQLiteProductRepository(database)

    with repository:
        repository.add(product)
        assert repository.get("A1") == product
        assert repository.get("missing") is None
        assert repository.all() == [product]

        with pytest.raises(ValueError, match="Duplicate SKU") as exc_info:
            repository.add(product)
        assert isinstance(exc_info.value.__cause__, sqlite3.IntegrityError)

    with pytest.raises(sqlite3.ProgrammingError):
        repository.all()

    with SQLiteProductRepository(database) as reopened:
        assert reopened.get("A1") == product


@pytest.mark.integration
def test_sqlite_repository_closes_after_context_exception(tmp_path):
    repository = SQLiteProductRepository(tmp_path / "failure.sqlite")

    with pytest.raises(RuntimeError, match="abort transaction"):
        with repository:
            repository.add(Product("A1", "Phone", "Electronics", 9.99, 2))
            raise RuntimeError("abort transaction")

    with pytest.raises(sqlite3.ProgrammingError):
        repository.get("A1")


@pytest.mark.integration
def test_sqlite_repository_closes_connection_when_schema_setup_fails(tmp_path):
    database = tmp_path / "invalid-schema.sqlite"
    database.write_bytes(b"not a sqlite database")

    with pytest.raises(sqlite3.DatabaseError, match="not a database"):
        SQLiteProductRepository(database)
