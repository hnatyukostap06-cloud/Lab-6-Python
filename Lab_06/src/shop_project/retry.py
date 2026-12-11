import asyncio
from typing import Awaitable, Callable, TypeVar


T = TypeVar("T")


async def retry_async(
    operation: Callable[[], Awaitable[T]],
    attempts: int = 3,
) -> T:
    if attempts < 1:
        raise ValueError("Кількість спроб має бути додатною")

    for attempt in range(attempts):
        try:
            return await operation()
        except Exception:
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(0)
    raise RuntimeError("Немає доступних спроб")
