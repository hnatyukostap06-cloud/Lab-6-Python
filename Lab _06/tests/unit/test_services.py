import pytest
from shop.services import DiscountService, InventoryService, ShopConfig, CatalogService


@pytest.mark.parametrize(("percent", "expected"), [
    (0, 100), (10, 90), (25, 75), (50, 50), (100, 0),
])
def test_discount_calculation(percent, expected):
    assert DiscountService(percent).apply(100) == pytest.approx(expected)


@pytest.mark.parametrize("percent", [-1, 100.01, 150])
def test_invalid_discount_is_rejected(percent):
    with pytest.raises(ValueError, match="Discount"):
        DiscountService(percent)


def test_discount_rejects_negative_price():
    with pytest.raises(ValueError, match="Price"):
        DiscountService(10).apply(-1)


def test_shop_config_accepts_zero_stock_threshold():
    assert ShopConfig(0).minimum_stock == 0


def test_shop_config_rejects_negative_threshold():
    with pytest.raises(ValueError, match="negative"):
        ShopConfig(-1)


def test_low_stock_returns_products_below_threshold(catalog):
    result = InventoryService(ShopConfig(5)).low_stock(catalog)
    assert [p.product_id for p in result] == [1]


def test_low_stock_includes_none_at_exact_threshold(product_factory):
    from shop.models import ProductCatalog
    catalog = ProductCatalog([product_factory(quantity=5)])
    assert InventoryService(ShopConfig(5)).low_stock(catalog) == []


def test_catalog_service_reads_from_repository(repository, laptop):
    service = CatalogService(repository)
    assert service.get_product(1) == laptop


def test_catalog_service_adds_through_repository(repository, product_factory):
    service = CatalogService(repository)
    product = product_factory(product_id=3)
    service.add_product(product)
    assert service.get_product(3) == product


@pytest.mark.parametrize("percent", [float("nan"), float("inf"), -float("inf"), "10", True])
def test_discount_rejects_non_finite_or_invalid_percent(percent):
    with pytest.raises(ValueError, match="Discount"):
        DiscountService(percent)


@pytest.mark.parametrize("price", [float("nan"), float("inf"), -float("inf"), "100", True])
def test_discount_rejects_non_finite_or_invalid_price(price):
    with pytest.raises(ValueError, match="Price"):
        DiscountService(10).apply(price)


@pytest.mark.parametrize("minimum_stock", [1.5, "5", True])
def test_shop_config_rejects_non_integer_threshold(minimum_stock):
    with pytest.raises(ValueError, match="integer"):
        ShopConfig(minimum_stock)
