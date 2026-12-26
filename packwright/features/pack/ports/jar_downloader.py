from typing import Protocol


class JarDownloader(Protocol):
    """Anything that can fetch a mod file, so tests can fake the network."""

    def download(self, file_id: int, name: str) -> bytes:
        """Returns the bytes of one mod file."""
