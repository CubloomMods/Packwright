"""What the pack features need from a mod platform."""

from typing import Protocol


class ModRepository(Protocol):
    """Looks mods up."""

    def info(self, slug_or_id: str) -> dict:
        """Project data: id, title and files."""

    def pick(self, info: dict, pin: int | None = None) -> dict:
        """The file to lock."""


class JarDownloader(Protocol):
    """Fetches the bytes of a locked file."""

    def download(self, file_id: int, name: str) -> bytes:
        """The content of one file."""
