import json
import tempfile
import unittest
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.quest_content.quest_build import build_quests
from packwright.shared.pack_config import PackConfig

BOOK = {
    'groups': {'road': 'Road'},
    'layout': {'perRow': 5, 'gap': 2.5},
    'boosts': {'tag': 'b', 'icons': 'x:', 'words': {}, 'shares': []},
    'chapters': [{'file': 'one', 'group': 'road', 'chained': True}],
}


class QuestBuildTests(unittest.TestCase):
    """Class QuestBuild behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.config = PackConfig(str(self.root), 'p', 'p', '1', landmarks={'places': 'places'})

    def write(self, relative: str, content: str) -> None:
        """A file of the scratch pack."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def book(self, check: dict) -> None:
        """A book of one quest with this check."""
        quest = {'key': 'a', 'title': 'A', 'icon': 'm:book', 'check': check, 'why': 'w', 'how': 'h'}
        self.write('content/quests/book.json', json.dumps(BOOK))
        chapter = {'title': 'One', 'icon': 'm:book', 'quests': [quest]}
        self.write('content/quests/chapters/one.json', json.dumps(chapter))

    def named(self) -> None:
        """A title for the place the book names."""
        self.write('content/quests/places.json', json.dumps({'steadings:hall': 'Find the hall'}))

    def dumps(self) -> None:
        """What the game has: one item and one place of the pack's own."""
        self.write('data/all_items.json', json.dumps({'items': ['m:book']}))
        self.write('data/entity_ids.txt', '')
        self.write('data/structure_ids.txt', '')
        (self.root / 'places' / 'hall').mkdir(parents=True)

    def test_build_quests_writes_the_book(self) -> None:
        self.book({'item': 'm:book'})
        self.assertEqual(build_quests(self.config), '1 quests in 1 chapters')
        quests = self.root / 'pack/overrides/config/ftbquests/quests'
        self.assertTrue((quests / 'chapters' / 'one.snbt').is_file())

    def test_build_quests_knows_the_packs_own_places(self) -> None:
        self.dumps()
        self.book({'place': 'steadings:hall'})
        self.named()
        build_quests(self.config)

    def test_build_quests_refuses_an_id_the_game_lacks(self) -> None:
        self.dumps()
        self.book({'kill': 'm:ghost'})
        with self.assertRaisesRegex(ContentError, 'm:ghost'):
            build_quests(self.config)


if __name__ == '__main__':
    unittest.main()
