from .models import Product


class ProductRepository:
    def __init__(self) -> None:
        self._products: dict[int, Product] = {}

    def add(self, product: Product) -> None:
        if product.product_id in self._products:
            raise ValueError("Product already exists")
        self._products[product.product_id] = product

    def get_by_id(self, product_id: int) -> Product | None:
        return self._products.get(product_id)

    def all(self) -> list[Product]:
        return list(self._products.values())
