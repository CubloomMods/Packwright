"""Where the places a pack has approved are kept."""

from typing import Protocol

from packwright.features.landmarks.model.landmark import Landmark


class PlaceSource(Protocol):
    """The places as their authors edit them."""

    def ids(self) -> list[str]:
        """Every place, sorted."""

    def load(self, place: str) -> Landmark:
        """One place; raises InvalidDataError when its files are missing or wrong."""
