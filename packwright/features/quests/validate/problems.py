from collections.abc import Iterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass


class Problems:
    """Collected validation messages, without repeats."""

    def __init__(self) -> None:
        self._messages: set[str] = set()

    def add(self, message: str) -> None:
        """Record a problem."""
        self._messages.add(message)

    def __bool__(self) -> bool:
        return bool(self._messages)

    def __iter__(self) -> Iterator[str]:
        return iter(sorted(self._messages))
