import csv
from pathlib import Path
from .exceptions import ProductImportError
from .models import Product


def import_products(path: Path) -> list[Product]:
    products: list[Product] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            required = {"product_id", "name", "category", "price", "quantity"}
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                raise ProductImportError("CSV header is missing required columns")
            for row_number, row in enumerate(reader, start=2):
                try:
                    products.append(Product(
                        product_id=int(row["product_id"]),
                        name=row["name"],
                        category=row["category"],
                        price=float(row["price"]),
                        quantity=int(row["quantity"]),
                    ))
                except (TypeError, ValueError, KeyError) as error:
                    raise ProductImportError(
                        f"Invalid product record at line {row_number}"
                    ) from error
    except OSError as error:
        raise ProductImportError("Cannot read products CSV file") from error
    return products
