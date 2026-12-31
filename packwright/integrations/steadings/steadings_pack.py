"""Where Steadings reads a pack's landmarks: config/steadings."""

from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.ports import PlaceSource


class SteadingsPack:
    """The landmark files a pack ships, under its overrides."""

    def __init__(self, places: PlaceSource, overrides: Path) -> None:
        """Ship what `places` holds into `overrides`."""
        self.places = places
        self.config = overrides / 'config' / 'steadings'

    def wanted(self, place: str) -> dict[Path, bytes]:
        """The landmark file, building and loot tables; raises InvalidDataError on a loot table with no file."""
        landmark = self.places.load(place)
        folder = landmark.template.parent
        loot = sorted((folder / 'loot').glob('*.json'))
        names = {path.stem for path in loot}
        for slot in landmark.loot:
            namespace, _, table = slot.table.partition(':')
            if namespace != 'steadings' or table.split('/')[0] != place or table.split('/')[-1] not in names:
                raise InvalidDataError(f'{folder}: loot table {slot.table} has no file in loot/')
        files = {
            self.config / 'landmarks' / f'{place}.json': self.text(folder / 'landmark.json'),
            self.config / 'templates' / landmark.template.name: landmark.template.read_bytes(),
        }
        for path in loot:
            files[self.config / 'loot_tables' / place / path.name] = self.text(path)
        return files

    def text(self, path: Path) -> bytes:
        """A text file with the line endings the pack commits."""
        return path.read_bytes().replace(b'\r\n', b'\n')

    def present(self) -> dict[Path, str]:
        """The landmark files, buildings and loot tables shipped now, each with its place."""
        found = {path: path.stem for path in (self.config / 'landmarks').glob('*.json')}
        found |= {path: path.stem for path in (self.config / 'templates').glob('*.nbt')}
        found |= {path: path.parent.name for path in (self.config / 'loot_tables').glob('*/*.json')}
        return found
