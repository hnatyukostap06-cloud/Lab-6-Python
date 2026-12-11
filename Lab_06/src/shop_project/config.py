from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StockConfig:
    minimum_quantity: int = 5

    def __post_init__(self) -> None:
        if self.minimum_quantity < 0:
            raise ValueError("Мінімальний залишок не може бути від'ємним")

    def is_low_stock(self, quantity: int) -> bool:
        return quantity < self.minimum_quantity
