from typing import Protocol


class ModRepository(Protocol):
    """Looks mods up."""

    def info(self, slug_or_id: str) -> dict:
        """Project data: id, title and files."""

    def pick(self, info: dict, pin: int | None = None) -> dict:
        """The file to lock."""
