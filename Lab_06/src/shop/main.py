"""Demo entry point for the online store."""

from decimal import Decimal

from .models import Cart, Category, InventoryItem, Product, StoreCatalog
from .repositories import InMemoryRepository
from .services import (
    CheckoutService,
    ConsoleNotifier,
    DemoPaymentGateway,
    InventoryService,
    PercentageDiscount,
)
from .value_objects import Money


def main() -> None:
    electronics = Category(1, "Електроніка", "Комп'ютерна техніка")
    laptop = Product(
        1,
        "Ноутбук Orion",
        electronics,
        Money(Decimal("32999.99")),
    )
    mouse = Product(
        2,
        "Миша Nova",
        electronics,
        Money(Decimal("899.00")),
    )

    catalog = StoreCatalog()
    catalog.add(laptop)
    catalog.add(mouse)

    stock = [
        InventoryItem(laptop, 4),
        InventoryItem(mouse, 25),
    ]

    repository = InMemoryRepository()
    inventory_service = InventoryService(repository)
    inventory_service.register(laptop)

    cart = Cart()
    cart.add(laptop)
    cart.add(mouse, 2)

    checkout = CheckoutService(
        DemoPaymentGateway(),
        ConsoleNotifier(),
        PercentageDiscount(10),
    )
    result = checkout.checkout(cart, "student@example.com")

    print("Каталог:", [product.name for product in catalog])
    print("Найдорожчий товар:", catalog.most_expensive())
    print("Вартість складських залишків:", sum(
        (item.stock_value.amount for item in stock),
        Decimal("0"),
    ), "UAH")
    print("Товар у repository:", inventory_service.find(laptop.id))
    print("Кошик:", len(cart), "одиниць")
    print("До сплати зі знижкою:", result.charged)


if __name__ == "__main__":
    main()
