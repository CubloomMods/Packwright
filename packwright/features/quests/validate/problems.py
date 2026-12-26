from collections.abc import Iterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass


class Problems:
    """Gathers every mistake found, so the build reports them all at once instead of the first."""

    def __init__(self) -> None:
        """Starts with no mistakes."""
        self._messages: set[str] = set()

    def add(self, message: str) -> None:
        """Records a mistake; the same one twice is kept once."""
        self._messages.add(message)

    def __bool__(self) -> bool:
        """True when at least one mistake was recorded."""
        return bool(self._messages)

    def __iter__(self) -> Iterator[str]:
        """The mistakes in alphabetical order."""
        return iter(sorted(self._messages))
