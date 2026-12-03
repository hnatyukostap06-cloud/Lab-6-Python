import json
import pytest
from shop.importers import import_products
from shop.models import ProductCatalog
from shop.services import InventoryService, ShopConfig
from shop.exporters import export_products


@pytest.mark.integration
def test_import_catalog_process_and_export(tmp_path):
    source = tmp_path / "incoming.csv"
    source.write_text(
        "product_id,name,category,price,quantity\n"
        "1,Laptop,Electronics,20000,2\n"
        "2,Mouse,Accessories,500,20\n",
        encoding="utf-8",
    )
    products = import_products(source)
    catalog = ProductCatalog(products)
    low_stock = InventoryService(ShopConfig(5)).low_stock(catalog)
    output = tmp_path / "catalog.json"
    export_products(catalog.products, output)

    exported = json.loads(output.read_text(encoding="utf-8"))
    assert len(exported) == 2
    assert [p.product_id for p in low_stock] == [1]
    assert catalog.inventory_value == pytest.approx(50000)


@pytest.mark.integration
def test_import_then_filter_and_export_category(tmp_path):
    source = tmp_path / "products.csv"
    source.write_text(
        "product_id,name,category,price,quantity\n"
        "1,Keyboard,Accessories,1500,4\n"
        "2,Monitor,Electronics,8000,3\n",
        encoding="utf-8",
    )
    catalog = ProductCatalog(import_products(source))
    selected = catalog.filter_by_category("Accessories")
    output = tmp_path / "accessories.json"
    export_products(selected, output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["name"] == "Keyboard"


@pytest.mark.integration
def test_catalog_repository_service_export_flow(tmp_path, laptop):
    from shop.repositories import ProductRepository
    from shop.services import CatalogService

    repository = ProductRepository()
    service = CatalogService(repository)
    service.add_product(laptop)
    found = service.get_product(1)
    output = tmp_path / "one.json"
    export_products([found], output)
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data[0]["product_id"] == 1
    assert data[0]["stock_value"] == pytest.approx(120000)
