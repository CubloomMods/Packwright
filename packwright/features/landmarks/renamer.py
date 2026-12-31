"""Changes a place's id."""

from collections.abc import Collection

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.check_place_id import check_place_id
from packwright.features.landmarks.ports import PlaceEditor, ShipLayout


class Renamer:
    """Renames a place at its source and drops the pack's old copy; ship writes the new one."""

    def __init__(self, places: PlaceEditor, layout: ShipLayout, released: Collection[str]) -> None:
        """Rename in `places`, clean `layout`, and refuse the ids in `released`."""
        self.places = places
        self.layout = layout
        self.released = released

    def rename(self, old: str, new: str) -> None:
        """Gives a place a new id.

        Raises InvalidDataError, changing nothing, for a released, unknown, taken or badly formed id.
        """
        check_place_id(new)
        ids = self.places.ids()
        if old not in ids:
            raise InvalidDataError(f'there is no place "{old}"')
        if new in ids:
            raise InvalidDataError(f'the place "{new}" already exists')
        if old in self.released:
            raise InvalidDataError(f'"{old}" is released: worlds know it by that id, so change only its name')
        stale = [path for path, place in self.layout.present().items() if place == old]
        self.places.rename(old, new)
        for path in stale:
            path.unlink()
