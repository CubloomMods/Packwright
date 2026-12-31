"""Copies approved places into the pack."""

from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.ports import PlaceSource, ShipLayout


class Shipper:
    """Writes the pack's copy of every place from its source."""

    def __init__(self, places: PlaceSource, layout: ShipLayout) -> None:
        """Read from `places` and write where `layout` says."""
        self.places = places
        self.layout = layout

    def ship(self) -> list[Path]:
        """Writes what differs, drops files a place no longer has and returns the changed paths.

        Raises InvalidDataError, before writing, when the pack holds a place that has no source.
        """
        wanted: dict[Path, bytes] = {}
        ids = self.places.ids()
        for place in ids:
            wanted.update(self.layout.wanted(place))
        present = self.layout.present()
        unknown = sorted({place for place in present.values() if place not in ids})
        if unknown:
            raise InvalidDataError(f'the pack ships places with no source: {", ".join(unknown)}')
        changed = []
        for path in sorted(present.keys() - wanted.keys()):
            path.unlink()
            changed.append(path)
        for path, content in wanted.items():
            if path.is_file() and path.read_bytes().replace(b'\r\n', b'\n') == content.replace(b'\r\n', b'\n'):
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            changed.append(path)
        return changed
