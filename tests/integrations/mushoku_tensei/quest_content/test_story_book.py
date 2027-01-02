import json
import tempfile
import unittest
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.integrations.ftbquests.ids import hid
from packwright.integrations.mushoku_tensei.quest_content.story_book import StoryBook

BOOK = {
    'groups': {'road': 'Road'},
    'layout': {'perRow': 2, 'gap': 2.5},
    'boosts': {'tag': 'b', 'icons': 'x:', 'words': {'mana': 'Mana'}, 'shares': []},
    'chapters': [{'file': 'one', 'group': 'road', 'chained': True}],
}


def quest(key: str, check: dict, **more: object) -> dict:
    """A quest as a chapter file writes it."""
    return {'key': key, 'title': key, 'icon': 'm:book', 'check': check, 'why': 'w', 'how': 'h', **more}


class StoryBookTests(unittest.TestCase):
    """Class StoryBook behaves correctly"""

    def load(self, *quests: dict, places: dict | None = None) -> StoryBook:
        """A book of one chapter holding these quests."""
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = Path(scratch.name)
        (folder / 'chapters').mkdir()
        (folder / 'book.json').write_text(json.dumps(BOOK), encoding='utf-8')
        chapter = {'title': 'One', 'icon': 'm:book', 'quests': list(quests)}
        (folder / 'chapters' / 'one.json').write_text(json.dumps(chapter), encoding='utf-8')
        if places is not None:
            (folder / 'places.json').write_text(json.dumps(places), encoding='utf-8')
        return StoryBook.load(folder)

    def test_chained_quests_wind_across_the_map(self) -> None:
        book = self.load(*(quest(k, {'item': 'm:book'}) for k in 'abc'))
        placed = [(q.x, q.y, q.deps) for q in book.chapters[0].quests()]
        self.assertEqual(placed, [(0.0, 0.0, []), (2.5, 0.0, ['a']), (2.5, 2.5, ['b'])])

    def test_a_repeated_key_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            self.load(quest('a', {'item': 'm:book'}), quest('a', {'item': 'm:book'}))

    def test_a_missing_field_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            self.load({'key': 'a'})

    def test_watched_quests_get_a_reward_and_a_task(self) -> None:
        book = self.load(quest('a', {'coins': 5}), quest('b', {'story': 'farm'}), quest('c', {'item': 'm:book'}))
        self.assertEqual([reward.id for reward in book.watched_rewards()], ['quest_one_a', 'quest_one_b'])
        self.assertEqual(sorted(book.watched_tasks()), ['quest_one_a', 'quest_one_b'])
        self.assertEqual(list(book.watched_facts()), ['story_farm'])

    def test_each_boost_is_named_under_its_reward(self) -> None:
        book = self.load(quest('a', {'item': 'm:book'}, boosts=[['mana', 30]]))
        self.assertIn('title: "Mana +30"', book.names())

    def test_each_place_task_is_named_after_its_place(self) -> None:
        book = self.load(
            quest('a', {'place': 'm:hall'}),
            quest('b', {'biome': 'm:taiga'}),
            places={'m:hall': 'Find the hall', 'm:taiga': 'Reach the taiga'},
        )
        names = book.names()
        self.assertIn(f'task.{hid("task:one:a:0")}.title: "Find the hall"', names)
        self.assertIn(f'task.{hid("task:one:b:0")}.title: "Reach the taiga"', names)

    def test_a_place_without_a_title_is_refused(self) -> None:
        for places in (None, {'m:other': 'Other'}):
            with self.subTest(places=places), self.assertRaisesRegex(ContentError, 'm:hall'):
                self.load(quest('a', {'place': 'm:hall'}), places=places)

    def test_ids_the_game_lacks_are_listed(self) -> None:
        book = self.load(quest('a', {'kill': 'm:ghost'}, gifts=['m:gold']))
        self.assertEqual(book.unknown_ids({'m:book'}, set(), set()), ['m:ghost', 'm:gold'])

    def test_a_missing_or_broken_book_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ContentError):
                StoryBook.load(Path(folder))
            (Path(folder) / 'book.json').write_text('{', encoding='utf-8')
            with self.assertRaises(ContentError):
                StoryBook.load(Path(folder))


if __name__ == '__main__':
    unittest.main()
