import json
from pathlib import Path
from .models import Product


def export_products(products: list[Product], path: Path) -> None:
    data = [
        {
            "product_id": p.product_id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "quantity": p.quantity,
            "stock_value": p.stock_value,
        }
        for p in products
    ]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
