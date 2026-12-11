from pathlib import Path
from typing import Protocol

from .shop.models import Category, InventoryItem, Product, StoreCatalog
from .shop.value_objects import Money
from .exporters import export_catalog_json


class ExternalProvider(Protocol):
    async def fetch(self) -> list[dict]: ...


async def import_process_export(provider: ExternalProvider, output_path: str | Path) -> StoreCatalog:
    records = await provider.fetch()
    catalog = StoreCatalog()

    for record in records:
        category = Category(int(record["category_id"]), str(record["category_name"]))
        product = Product(
            int(record["id"]),
            str(record["name"]),
            category,
            Money(record["price"], str(record["currency"])),
            str(record.get("description", "")),
        )
        catalog.add(product)
        InventoryItem(product, int(record["quantity"]))

    export_catalog_json(catalog, output_path)
    return catalog
