import os
from .services import ShopConfig


def load_config() -> ShopConfig:
    raw_value = os.getenv("SHOP_MINIMUM_STOCK", "5")
    try:
        minimum_stock = int(raw_value)
    except ValueError as error:
        raise ValueError("SHOP_MINIMUM_STOCK must be an integer") from error
    return ShopConfig(minimum_stock=minimum_stock)
