"""JSON export."""

import json
from pathlib import Path
from typing import Iterable

from .models import Product


def export_products(products: Iterable[Product], path: str | Path) -> None:
    records = [{"sku": p.sku, "name": p.name, "category": p.category,
                "price": str(p.price), "quantity": p.quantity} for p in products]
    Path(path).write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
