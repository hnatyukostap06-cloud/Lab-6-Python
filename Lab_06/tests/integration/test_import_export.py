from shop.exporters import export_catalog_json
from shop.importers import import_products_csv
from shop.models import Category, Product, StoreCatalog
from shop.value_objects import Money


def test_import_export_pipeline(tmp_path):
    csv_path = tmp_path / "import.csv"
    csv_path.write_text(
        "id,name,category_id,category_name,price,currency,quantity,description\n"
        "1,Phone,1,Електроніка,12000,UAH,4,Smartphone\n",
        encoding="utf-8",
    )
    output = tmp_path / "export.json"

    records = import_products_csv(csv_path)
    catalog = StoreCatalog()
    for record in records:
        category = Category(record["category_id"], record["category_name"])
        product = Product(
            record["id"],
            record["name"],
            category,
            Money(record["price"], record["currency"]),
            record["description"],
        )
        catalog.add(product)
    export_catalog_json(catalog, output)

    assert len(catalog) == 1
    assert "Phone" in output.read_text(encoding="utf-8")
