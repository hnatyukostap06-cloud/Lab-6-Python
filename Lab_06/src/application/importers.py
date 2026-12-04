"""CSV import for product records."""

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import UUID, uuid4

from .models import Product


class ProductImportError(ValueError):
    """Raised when a CSV row cannot be converted into a product."""


@dataclass(frozen=True, slots=True)
class ImportBatch:
    batch_id: UUID
    imported_at: datetime
    products: tuple[Product, ...]


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_batch_id() -> UUID:
    return uuid4()


def import_products(path: str | Path) -> list[Product]:
    products = []
    with Path(path).open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file, strict=True)
        required = {"sku", "name", "category", "price", "quantity"}
        try:
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                raise ProductImportError("CSV header must contain sku,name,category,price,quantity")
            for row in reader:
                line = reader.line_num
                try:
                    if None in row:
                        raise ValueError("record has more columns than the header")
                    products.append(
                        Product(
                            row["sku"],
                            row["name"],
                            row["category"],
                            Decimal(row["price"]),
                            int(row["quantity"]),
                        )
                    )
                except (TypeError, ValueError, InvalidOperation) as exc:
                    raise ProductImportError(f"Malformed product record on line {line}: {exc}") from exc
        except csv.Error as exc:
            raise ProductImportError(
                f"Malformed CSV structure near line {reader.line_num}: {exc}"
            ) from exc
    return products


def import_product_batch(path: str | Path) -> ImportBatch:
    products = tuple(import_products(path))
    return ImportBatch(
        batch_id=_new_batch_id(),
        imported_at=_utc_now(),
        products=products,
    )
