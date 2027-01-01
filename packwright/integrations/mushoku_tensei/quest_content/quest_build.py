"""Writes a pack's quest book from its content files."""

import json

from packwright.core.content_error import ContentError
from packwright.integrations.ftbquests.writer import FtbQuestsWriter
from packwright.integrations.mushoku_tensei.quest_content.story_book import StoryBook
from packwright.shared.pack_config import PackConfig


def build_quests(config: PackConfig) -> str:
    """Writes the book into the overrides and returns what was written.

    Raises ContentError on an id that the pack's dumps do not have.
    """
    book = StoryBook.load(config.path('content/quests'))
    _check_ids(config, book)
    overrides = config.path(config.overrides)
    quest_dir = overrides / 'config' / 'ftbquests' / 'quests'
    art_dir = overrides / 'kubejs' / 'assets' / 'kubejs' / 'textures' / 'gui' / 'quests'
    FtbQuestsWriter(quest_dir, art_dir, dict(book.groups)).write(book.chapters)
    names = quest_dir / 'lang' / 'en_us.snbt'
    names.parent.mkdir(parents=True, exist_ok=True)
    names.write_text(book.reward_names(), encoding='utf-8', newline='\n')
    return f'{len(book.entries())} quests in {len(book.chapters)} chapters'


def _check_ids(config: PackConfig, book: StoryBook) -> None:
    """Fails on an id the game does not have, when the pack keeps dumps of them under `data/`."""
    data = config.path('data')
    if not (data / 'all_items.json').is_file():
        return
    items = set(json.loads((data / 'all_items.json').read_text(encoding='utf-8'))['items'])
    creatures = set((data / 'entity_ids.txt').read_text(encoding='utf-8').split())
    places = set((data / 'structure_ids.txt').read_text(encoding='utf-8').split())
    folder = config.landmarks.get('places')
    if folder and config.path(folder).is_dir():
        places |= {'steadings:' + place.name for place in config.path(folder).iterdir()}
    unknown = book.unknown_ids(items, creatures, places)
    if unknown:
        raise ContentError(f'the quest book names ids the game does not have: {unknown}')
