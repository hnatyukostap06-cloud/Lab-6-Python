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
    destination = Path(path)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
