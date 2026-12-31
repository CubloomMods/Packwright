"""Changes to the folders places are kept in."""

from typing import Protocol


class PlaceEditor(Protocol):
    """Creates and renames places at their source."""

    def ids(self) -> list[str]:
        """Every place, sorted."""

    def rename(self, old: str, new: str) -> None:
        """Move a place to a new id, with the references its own files hold."""

    def create(self, place: str, name: str, size: tuple[int, int, int], no_monster_spawns: int) -> None:
        """Start an empty place on flat ground."""
