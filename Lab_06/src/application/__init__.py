"""Навчальний пакет інтернет-магазину."""

from .config import ShopConfig
from .models import Product
from .services import Catalog

__all__ = ["Product", "Catalog", "ShopConfig"]
