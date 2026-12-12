from dataclasses import dataclass
import os


@dataclass(frozen=True, slots=True)
class StockConfig:
    minimum_quantity: int = 5

    def __post_init__(self) -> None:
        if self.minimum_quantity < 0:
            raise ValueError("Мінімальний залишок не може бути від'ємним")

    def is_low_stock(self, quantity: int) -> bool:
        return quantity < self.minimum_quantity


def stock_config_from_env() -> StockConfig:
    raw = os.getenv("MINIMUM_STOCK")
    if raw is None:
        return StockConfig()
    try:
        return StockConfig(int(raw))
    except ValueError as exc:
        raise ValueError("MINIMUM_STOCK має бути цілим невід'ємним числом") from exc
