import pytest

from application.config import ConfigurationError, ShopConfig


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


def test_shop_config_reads_json_file(tmp_path):
    path = tmp_path / "shop-config.json"
    path.write_text('{"minimum_stock": 3}', encoding="utf-8")

    assert ShopConfig.from_json(path) == ShopConfig(minimum_stock=3)


def test_shop_config_json_defaults_missing_setting(tmp_path):
    path = tmp_path / "shop-config.json"
    path.write_text("{}", encoding="utf-8")

    assert ShopConfig.from_json(path) == ShopConfig()


@pytest.mark.parametrize(
    "content",
    ["[]", '{"unexpected": 1}', '{"minimum_stock": true}', '{"minimum_stock": -1}'],
)
def test_invalid_shop_config_json_is_rejected(tmp_path, content):
    path = tmp_path / "invalid-config.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ConfigurationError):
        ShopConfig.from_json(path)


@pytest.mark.parametrize(
    ("filename", "expected_cause"),
    [
        ("malformed.json", ValueError),
        ("missing.json", FileNotFoundError),
    ],
)
def test_shop_config_json_load_errors_preserve_cause(tmp_path, filename, expected_cause):
    path = tmp_path / filename
    if filename == "malformed.json":
        path.write_text("{", encoding="utf-8")

    with pytest.raises(ConfigurationError) as exc_info:
        ShopConfig.from_json(path)

    assert isinstance(exc_info.value.__cause__, expected_cause)
