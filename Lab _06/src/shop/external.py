class AsyncStockProvider:
    """Приклад асинхронної зовнішньої залежності без реального мережевого виклику."""

    def __init__(self, client) -> None:
        self.client = client

    async def get_remote_stock(self, product_id: int) -> int:
        response = await self.client.fetch_stock(product_id)
        return int(response["quantity"])
