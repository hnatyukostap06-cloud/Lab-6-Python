"""Generic in-memory repository and repository abstraction."""
from typing import Generic, Protocol, TypeVar


class HasId(Protocol):
    id: int


T = TypeVar("T", bound=HasId)


class Repository(Protocol[T]):
    def add(self, item: T) -> None: ...
    def get(self, item_id: int) -> T | None: ...
    def all(self) -> list[T]: ...
    def remove(self, item_id: int) -> bool: ...


class InMemoryRepository(Generic[T]):
    def __init__(self) -> None:
        self._items: dict[int, T] = {}

    def add(self, item: T) -> None:
        if item.id in self._items:
            raise ValueError(f"Об'єкт з id={item.id} уже існує")
        self._items[item.id] = item

    def get(self, item_id: int) -> T | None:
        return self._items.get(item_id)

    def all(self) -> list[T]:
        return list(self._items.values())

    def remove(self, item_id: int) -> bool:
        return self._items.pop(item_id, None) is not None
