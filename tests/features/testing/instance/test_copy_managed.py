import json
import shutil
import tempfile
import unittest
from pathlib import Path

from packwright.features.testing.instance.copy_managed import copy_managed


class CopyManagedTests(unittest.TestCase):
    """Class CopyManaged behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.game = self.root / 'game'

    def write(self, relative: str, content: str = 'x') -> Path:
        """A file of the scratch folder."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def test_copy_managed_removes_what_the_source_dropped_and_keeps_the_games_files(self) -> None:
        script = self.write('source/scripts/old/a.js')
        self.write('source/config/b.json')
        copy_managed([self.root / 'source'], self.game)
        world = self.write('game/saves/world/level.dat')
        shutil.rmtree(script.parents[1])
        copy_managed([self.root / 'source'], self.game)
        self.assertFalse((self.game / 'scripts').exists())
        self.assertTrue((self.game / 'config' / 'b.json').is_file())
        self.assertTrue(world.is_file())

    def test_copy_managed_removes_the_files_of_a_source_that_is_no_longer_given(self) -> None:
        self.write('base/a.txt', 'base')
        self.write('own/a.txt', 'own')
        self.write('own/b.txt')
        copy_managed([self.root / 'base', self.root / 'own'], self.game)
        self.assertEqual((self.game / 'a.txt').read_text(encoding='utf-8'), 'own')
        copy_managed([self.root / 'base'], self.game)
        self.assertEqual((self.game / 'a.txt').read_text(encoding='utf-8'), 'base')
        self.assertFalse((self.game / 'b.txt').exists())

    def test_copy_managed_never_removes_outside_the_game_folder(self) -> None:
        outside = self.write('outside.txt')
        self.write('game/packwright-copied.json', json.dumps(['../outside.txt', str(outside), 7]))
        copy_managed([], self.game)
        self.assertTrue(outside.is_file())

    def test_copy_managed_with_a_broken_record_removes_nothing(self) -> None:
        kept = self.write('game/a.txt')
        for content in ('{', '{}'):
            with self.subTest(content=content):
                self.write('game/packwright-copied.json', content)
                copy_managed([], self.game)
                self.assertTrue(kept.is_file())


if __name__ == '__main__':
    unittest.main()
