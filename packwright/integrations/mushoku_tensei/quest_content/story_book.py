"""The whole quest book, read from a pack's content files."""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access.reward import Reward
from packwright.integrations.ftbquests.boost import Boost
from packwright.integrations.ftbquests.boost_style import BoostStyle
from packwright.integrations.ftbquests.ids import hid
from packwright.integrations.ftbquests.snbt import q
from packwright.integrations.mushoku_tensei.quest_content import checks
from packwright.integrations.mushoku_tensei.quest_content.entry import Entry
from packwright.integrations.mushoku_tensei.quest_content.story_chapter import StoryChapter


@dataclass(frozen=True)
class StoryBook:
    """`book.json`, one file per chapter under `chapters/` and, in `places.json`, what to call each place."""

    # The sidebar headings by group.
    groups: Mapping[str, str]
    # The chapters in the order of the sidebar.
    chapters: tuple[StoryChapter, ...]
    # The title of the task for each biome and structure, by id: the quest mod would show the id itself.
    places: Mapping[str, str]

    @staticmethod
    def load(folder: Path) -> StoryBook:
        """Reads the book in `folder`.

        Raises ContentError on a missing part, a repeated quest key or a biome or structure without a title.
        """
        book = _read(folder / 'book.json')
        try:
            boosts = book['boosts']
            style = BoostStyle(boosts['tag'], boosts['icons'], boosts['words'], tuple(boosts['shares']))
            chapters = tuple(
                _chapter(folder, listed, style, book['layout']['perRow'], book['layout']['gap'])
                for listed in book['chapters']
            )
            names = folder / 'places.json'
            found = StoryBook(book['groups'], chapters, _read(names) if names.is_file() else {})
        except KeyError as error:
            raise ContentError(f'{folder}: a quest file lacks {error}') from error
        keys = Counter(entry.key for _, entry in found.entries())
        repeated = sorted(key for key, count in keys.items() if count > 1)
        if repeated:
            raise ContentError(f'quest keys used twice: {repeated}')
        unnamed = sorted({place for _, _, place in found.place_tasks()} - set(found.places))
        if unnamed:
            raise ContentError(f'places.json has no title for: {unnamed}')
        return found

    def entries(self) -> list[tuple[str, Entry]]:
        """Every quest with the chapter it is in."""
        return [(chapter.key, entry) for chapter in self.chapters for entry in chapter.entries]

    def place_tasks(self) -> list[tuple[str, str, str]]:
        """Each quest that a biome or a structure completes: its chapter, its key and the place's id."""
        return [
            (chapter, entry.key, str(entry.check[word]))
            for chapter, entry in self.entries()
            for word in ('place', 'biome')
            if word in entry.check
        ]

    def watched_rewards(self) -> tuple[Reward, ...]:
        """One Equivalent Access reward for every quest Minecraft cannot check by itself."""
        found = []
        for chapter, entry in self.entries():
            name = f'quest_{chapter}_{entry.key}'
            condition = checks.condition(entry.check)
            word = checks.kind(entry.check)
            if condition is not None:
                found.append(Reward(name, entry.title, requires=[condition]))
            elif word in checks.COUNTED:
                found.append(Reward(name, entry.title, coins=int(str(entry.check[word])), stat=word))
        return tuple(found)

    def watched_tasks(self) -> dict[str, str]:
        """The FTB Quests task each reward fills: the quest's first task, by reward id."""
        watched = {reward.id for reward in self.watched_rewards()}
        return {
            f'quest_{chapter}_{entry.key}': hid(f'task:{chapter}:{entry.key}:0')
            for chapter, entry in self.entries()
            if f'quest_{chapter}_{entry.key}' in watched
        }

    def watched_facts(self) -> dict[str, str]:
        """Every fact the watched quests read, with its place in the saved data."""
        wanted = [condition for reward in self.watched_rewards() for condition in reward.requires]
        names = {str(condition.get('fact') or condition.get('known')) for condition in wanted}
        return {name: checks.path(name) for name in sorted(names)}

    def boosts(self) -> list[tuple[str, Boost]]:
        """Every boost reward with the id it has in the book."""
        return [
            (hid(f'reward:{chapter.key}:{quest.key}:{number}'), reward)
            for chapter in self.chapters
            for quest in chapter.quests()
            for number, reward in enumerate(quest.rewards)
            if isinstance(reward, Boost)
        ]

    def names(self) -> str:
        """The translation file naming each boost and each place task.

        The quest mod ignores a name written on a reward, and would call a place task by the place's id.
        """
        lines = [f'\treward.{code}.title: {q(reward.title())}' for code, reward in self.boosts()]
        lines += [
            f'\ttask.{hid(f"task:{chapter}:{key}:0")}.title: {q(self.places[place])}'
            for chapter, key, place in self.place_tasks()
        ]
        return '{\n' + '\n'.join(lines) + '\n}\n'

    def unknown_ids(self, items: set[str], creatures: set[str], places: set[str]) -> list[str]:
        """Ids the book names that the game does not have."""
        known = {'item': items, 'kill': creatures, 'place': places}
        named = []
        for _, entry in self.entries():
            word = checks.kind(entry.check)
            if word in known:
                named.append((word, str(entry.check[word])))
            named += [('item', name) for name in (entry.icon, *entry.gifts)]
        named += [('item', chapter.icon) for chapter in self.chapters]
        return sorted({name for word, name in named if name not in known[word]})


def _read(file: Path) -> dict:
    """A JSON file. Raises ContentError when it is missing or broken."""
    try:
        return json.loads(file.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ContentError(f'{file}: {error}') from error


def _chapter(folder: Path, listed: Mapping, style: BoostStyle, per_row: int, gap: float) -> StoryChapter:
    """One chapter of the list in `book.json`."""
    data = _read(folder / 'chapters' / (listed['file'] + '.json'))
    entries = tuple(
        Entry(
            quest['key'],
            quest['title'],
            quest['icon'],
            quest['check'],
            quest['why'],
            quest['how'],
            tuple(quest.get('gifts', ())),
            tuple((kind, amount) for kind, amount in quest.get('boosts', ())),
        )
        for quest in data['quests']
    )
    return StoryChapter(
        listed['file'], data['title'], data['icon'], entries, listed['group'], listed['chained'], style, per_row, gap
    )
