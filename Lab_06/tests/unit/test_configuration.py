import pytest

from shop.config import StockConfig, stock_config_from_env


def test_module_scope_stock_config_fixture(module_stock_config):
    assert module_stock_config.minimum_quantity == 5


def test_environment_configuration(monkeypatch):
    monkeypatch.setenv("MINIMUM_STOCK", "3")
    assert stock_config_from_env().minimum_quantity == 3


def test_invalid_environment_configuration(monkeypatch):
    monkeypatch.setenv("MINIMUM_STOCK", "bad")
    with pytest.raises(ValueError):
        stock_config_from_env()
