import pytest

from application.config import ShopConfig


def test_shop_config_reads_minimum_stock_from_environment(monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", "4")
    assert ShopConfig.from_environment() == ShopConfig(minimum_stock=4)


def test_shop_config_defaults_when_environment_variable_is_missing(monkeypatch):
    monkeypatch.delenv("SHOP_MINIMUM_STOCK", raising=False)
    assert ShopConfig.from_environment() == ShopConfig()


@pytest.mark.parametrize("minimum", [-1, 1.2, True])
def test_invalid_minimum_stock(minimum):
    with pytest.raises(ValueError, match="non-negative integer"):
        ShopConfig(minimum)


@pytest.mark.parametrize("value", ["not-an-integer", "1.5", "-1"])
def test_invalid_environment_stock_configuration(value, monkeypatch):
    monkeypatch.setenv("SHOP_MINIMUM_STOCK", value)
    with pytest.raises(ValueError):
        ShopConfig.from_environment()
