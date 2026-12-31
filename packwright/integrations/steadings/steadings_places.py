"""The places of a pack, one folder each, in the form of Steadings' landmark files."""

import json
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import Landmark, LootSlot, ResidentSlot


class SteadingsPlaces:
    """Reads `<folder>/<id>/landmark.json` and the building beside it."""

    def __init__(self, folder: Path) -> None:
        """Read the places under `folder`."""
        self.folder = folder

    def ids(self) -> list[str]:
        """Every folder that holds a landmark file, sorted."""
        return sorted(path.parent.name for path in self.folder.glob('*/landmark.json'))

    def load(self, place: str) -> Landmark:
        """One place; raises InvalidDataError when its landmark file or building is missing or wrong."""
        folder = self.folder / place
        try:
            data = json.loads((folder / 'landmark.json').read_text(encoding='utf-8'))
            landmark = Landmark(
                id=place,
                name=data['name'],
                template=folder / data['template'],
                anchor=tuple(data['anchor']['at']),
                residents=tuple(
                    ResidentSlot(name, slot['entity'], tuple(tuple(at) for at in slot['at']))
                    for name, slot in data.get('residents', {}).items()
                ),
                loot=tuple(
                    LootSlot(name, slot['table'], tuple(tuple(at) for at in slot['at']))
                    for name, slot in data.get('loot', {}).items()
                ),
                no_monster_spawns=data.get('noMonsterSpawns', 0),
            )
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            raise InvalidDataError(f'{folder}: not a readable place ({error!r})') from error
        if not landmark.template.is_file():
            raise InvalidDataError(f'{folder}: the building {landmark.template.name} is missing')
        return landmark
