"""Where a pack keeps the copies of its places."""

from pathlib import Path
from typing import Protocol


class ShipLayout(Protocol):
    """Maps a place to the files a pack ships for it."""

    def wanted(self, place: str) -> dict[Path, bytes]:
        """The files the pack should hold for a place."""

    def present(self) -> dict[Path, str]:
        """The shipped files the pack holds now, each with the place it belongs to."""
