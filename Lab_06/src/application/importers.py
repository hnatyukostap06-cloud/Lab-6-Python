"""CSV import for product records."""

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .models import Product


class ProductImportError(ValueError):
    """Raised when a CSV row cannot be converted into a product."""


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
