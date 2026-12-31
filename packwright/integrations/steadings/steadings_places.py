"""The places of a pack, one folder each, in the form of Steadings' landmark files."""

import json
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Landmark, LootSlot, ResidentSlot, Template
from packwright.features.landmarks.ports import TemplateStore
from packwright.features.landmarks.read_position import read_position


class SteadingsPlaces:
    """Reads `<folder>/<id>/landmark.json` and the building beside it."""

    def __init__(self, folder: Path, templates: TemplateStore) -> None:
        """Keep the places under `folder`, saving new buildings with `templates`."""
        self.folder = folder
        self.templates = templates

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
                anchor=read_position(data['anchor']['at']),
                residents=tuple(
                    ResidentSlot(name, slot['entity'], tuple(read_position(at) for at in slot['at']))
                    for name, slot in data.get('residents', {}).items()
                ),
                loot=tuple(
                    LootSlot(name, slot['table'], tuple(read_position(at) for at in slot['at']))
                    for name, slot in data.get('loot', {}).items()
                ),
                no_monster_spawns=data.get('noMonsterSpawns', 0),
                y_offset=int(data.get('yOffset', 0)),
            )
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            raise InvalidDataError(f'{folder}: not a readable place ({error!r})') from error
        if data['template'] != f'{place}.nbt':
            raise InvalidDataError(f'{folder}: the building must be named {place}.nbt')
        if not landmark.template.is_file():
            raise InvalidDataError(f'{folder}: the building {landmark.template.name} is missing')
        return landmark

    def rename(self, old: str, new: str) -> None:
        """Moves the folder and rewrites its building's name and loot table ids, leaving the rest as written."""
        folder = self.folder / old
        if (self.folder / new).exists():
            raise InvalidDataError(f'{self.folder / new} already exists')
        text = (folder / 'landmark.json').read_bytes()
        if (folder / f'{old}.nbt').is_file():
            (folder / f'{old}.nbt').rename(folder / f'{new}.nbt')
            text = text.replace(f'"{old}.nbt"'.encode(), f'"{new}.nbt"'.encode())
        text = text.replace(f'"steadings:{old}/'.encode(), f'"steadings:{new}/'.encode())
        (folder / 'landmark.json').write_bytes(text)
        folder.rename(self.folder / new)

    def create(self, place: str, name: str, size: tuple[int, int, int], no_monster_spawns: int) -> None:
        """A flat grass floor with air above, and a landmark file with no residents or loot yet."""
        folder = self.folder / place
        if folder.exists():
            raise InvalidDataError(f'{folder} already exists')
        if not all(0 < value <= 256 for value in size):
            raise InvalidDataError(f'each side of a place is 1 to 256 blocks, not {list(size)}')
        template = Template(size)
        for x in range(size[0]):
            for z in range(size[2]):
                template.put((x, 0, z), BlockState('minecraft:grass_block', (('snowy', 'false'),)))
                for y in range(1, size[1]):
                    template.put((x, y, z), BlockState('minecraft:air'))
        self.templates.write(template, folder / f'{place}.nbt')
        data = {
            'name': name,
            'template': f'{place}.nbt',
            'anchor': {'at': [size[0] // 2, 1, size[2] // 2], 'block': 'keep', 'hardness': 20},
            'residents': {},
            'loot': {},
            'noMonsterSpawns': no_monster_spawns,
        }
        (folder / 'landmark.json').write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
