"""Навчальний пакет інтернет-магазину."""

from .models import Product
from .services import Catalog, ShopConfig

__all__ = ["Product", "Catalog", "ShopConfig"]
