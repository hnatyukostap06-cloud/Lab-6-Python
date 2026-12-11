import json
from pathlib import Path


def export_catalog_json(catalog, path: str | Path) -> None:
    data = [
        {
            "id": product.id,
            "name": product.name,
            "category": product.category.name,
            "price": str(product.price.amount),
            "currency": product.price.currency,
            "description": product.description,
        }
        for product in catalog
    ]
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
