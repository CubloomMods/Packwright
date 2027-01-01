"""A pack's compasses: its own landmarks, read from their landmark files, and places found by structure."""

import json
from collections.abc import Mapping
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.core.content_file import read_json
from packwright.integrations.equivalent_access.compass_place import CompassPlace
from packwright.integrations.equivalent_access.places_file import SHOWN, places_file


def landmark(mod: str, place: str, listed: Mapping, places: Path) -> CompassPlace:
    """A landmark's compass, found through Steadings and listed under the mod."""
    data = read_json(places / place / 'landmark.json')
    # Faces tell places apart, so the story's own creatures come before villagers.
    entities = [slot['entity'] for slot in data['residents'].values()]
    residents = sorted(dict.fromkeys(entities), key=lambda entity: entity == 'minecraft:villager')
    return CompassPlace(
        id=f'{mod}:{place}',
        price=listed['price'],
        name=data['name'],
        category='landmarks',
        description=listed['description'],
        danger=listed['danger'],
        command=f'steadings locate steadings:{place}',
        result='steadings:locate',
        residents=tuple(residents[:SHOWN]),
        loot=treasures(mod, places / place / 'loot'),
    )


def treasures(mod: str, folder: Path) -> tuple[str, ...]:
    """The items of a place's chests, its treasure first."""
    found: dict[str, None] = {}
    for table in sorted(folder.glob('*.json'), key=lambda file: (file.stem != 'treasure', file.stem)):
        for pool in json.loads(table.read_text(encoding='utf-8'))['pools']:
            found.update((entry['name'], None) for entry in pool['entries'] if 'name' in entry)
    # The mod's own items say more of a place than bread does.
    return tuple(sorted(found, key=lambda item: not item.startswith(mod + ':'))[:SHOWN])


def structure_place(mod: str, place: str, listed: Mapping) -> CompassPlace:
    """A place of the mod's own, found by its structures."""
    return CompassPlace(
        id=f'{mod}:{place}',
        price=listed['price'],
        name=listed['name'],
        category=listed['category'],
        description=listed['description'],
        danger=listed['danger'],
        structures=tuple(listed['structures']),
        residents=tuple(listed['residents']),
    )


def compass_file(content: Mapping, places: Path) -> dict[str, object]:
    """The compass file of `compasses.json`. `places` is the folder of the pack's landmarks."""
    try:
        mod = content['mod']
        found = [landmark(mod, place, listed, places) for place, listed in content['landmarks'].items()]
        found += [structure_place(mod, place, listed) for place, listed in content['places'].items()]
        return places_file(tuple(found)) | {'icons': content['icons']}
    except KeyError as error:
        raise ContentError(f'compasses.json or a landmark file lacks {error}') from error
