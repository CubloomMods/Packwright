from typing import Protocol


class JarDownloader(Protocol):
    """Fetches the bytes of a locked file."""

    def download(self, file_id: int, name: str) -> bytes:
        """The content of one file."""
