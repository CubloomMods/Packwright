"""Mineshoku's own pictures for the schools and spells on a skill page.

The page only takes items as icons. A knowledge book, which players never get, shows one picture per number; the
pictures stay in the mod and are only pointed at.
"""

import json
from collections.abc import Sequence
from pathlib import Path

BOOK_ITEM = 'minecraft:knowledge_book'
# The mod's folders of pictures, which Minecraft does not load for items by itself.
SPELL_ART = 'gui/icon/spell'
SCHOOL_ART = 'gui/icons/magic_schools'


def art(folder: str, name: str) -> str:
    """The id of one of the mod's pictures."""
    return f'mushoku_tensei:{folder}/{name}'


def numbers(textures: Sequence[str]) -> dict[str, int]:
    """The number that makes the book show each picture, counted from 1 in name order."""
    return {texture: number for number, texture in enumerate(sorted(set(textures)), start=1)}


def stack(number: int) -> dict[str, object]:
    """The item stack that shows the picture of one number."""
    return {'id': BOOK_ITEM, 'count': 1, 'components': {'minecraft:custom_model_data': number}}


def model_files(textures: Sequence[str]) -> dict[str, object]:
    """Every resource pack file the pictures need, by its path under the assets folder."""
    files: dict[str, object] = {}
    overrides = []
    for texture, number in numbers(textures).items():
        name = texture.rsplit('/', 1)[1]
        kind = 'school' if SCHOOL_ART in texture else 'spell'
        files[f'skill_icons/models/item/{kind}/{name}.json'] = _model(texture)
        overrides.append({'predicate': {'custom_model_data': number}, 'model': f'skill_icons:item/{kind}/{name}'})
    book = _model('minecraft:item/knowledge_book') | {'overrides': overrides}
    files['minecraft/models/item/knowledge_book.json'] = book
    sources = [{'type': 'directory', 'source': source, 'prefix': source + '/'} for source in (SPELL_ART, SCHOOL_ART)]
    files['minecraft/atlases/blocks.json'] = {'sources': sources}
    return files


def write(files: dict[str, object], folder: Path) -> None:
    """Writes the files the same way on every system."""
    for relative, content in files.items():
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(content, indent=2) + '\n', encoding='utf-8', newline='\n')


def _model(texture: str) -> dict[str, object]:
    """A flat item model showing one picture."""
    return {'parent': 'minecraft:item/generated', 'textures': {'layer0': texture}}
