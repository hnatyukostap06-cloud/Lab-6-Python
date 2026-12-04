"""Application configuration."""

import json
import os
from dataclasses import dataclass
from pathlib import Path


class ConfigurationError(ValueError):
    """Raised when an application configuration file is invalid."""


@dataclass(frozen=True, slots=True)
class ShopConfig:
    minimum_stock: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.minimum_stock, bool) or not isinstance(self.minimum_stock, int) or self.minimum_stock < 0:
            raise ValueError("Minimum stock must be a non-negative integer")

    @classmethod
    def from_environment(cls) -> "ShopConfig":
        raw_value = os.environ.get("SHOP_MINIMUM_STOCK")
        if raw_value is None:
            return cls()
        try:
            minimum_stock = int(raw_value)
        except ValueError as exc:
            raise ValueError("SHOP_MINIMUM_STOCK must be an integer") from exc
        return cls(minimum_stock=minimum_stock)

    @classmethod
    def from_json(cls, path: str | Path) -> "ShopConfig":
        try:
            with Path(path).open(encoding="utf-8") as config_file:
                data = json.load(config_file)
        except (OSError, json.JSONDecodeError) as exc:
            raise ConfigurationError(f"Could not load shop configuration: {path}") from exc

        if not isinstance(data, dict):
            raise ConfigurationError("Shop configuration must be a JSON object")

        unknown_keys = set(data) - {"minimum_stock"}
        if unknown_keys:
            names = ", ".join(sorted(unknown_keys))
            raise ConfigurationError(f"Unknown shop configuration fields: {names}")

        try:
            return cls(minimum_stock=data.get("minimum_stock", 0))
        except ValueError as exc:
            raise ConfigurationError("Invalid minimum_stock in shop configuration") from exc
