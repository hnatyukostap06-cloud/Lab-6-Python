"""JSON export."""

import json
import os
import tempfile
from pathlib import Path
from typing import Iterable

from .models import Product


def export_products(products: Iterable[Product], path: str | Path) -> None:
    destination = Path(path)
    records = [
        {
            "sku": product.sku,
            "name": product.name,
            "category": product.category,
            "price": str(product.price),
            "quantity": product.quantity,
        }
        for product in products
    ]
    serialized = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    temporary_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(serialized)
        os.replace(temporary_path, destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
