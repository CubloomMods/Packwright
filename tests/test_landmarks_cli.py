import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from packwright.cli import main


class LandmarksCliTests(unittest.TestCase):
    """Class LandmarksCli behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        config = {'name': 'P', 'slug': 'P', 'version': '1'}
        config['landmarks'] = {'places': 'places', 'monsterRadius': 48, 'margin': 2, 'mentions': ['notes']}
        (self.root / 'packwright.json').write_text(json.dumps(config), encoding='utf-8')
        (self.root / 'notes').mkdir()
        (self.root / 'notes' / 'a.md').write_text('the inn', encoding='utf-8')

    def run_action(self, *args: str) -> tuple[int, str]:
        """One landmarks command on the test pack."""
        output = StringIO()
        with redirect_stdout(output):
            code = main(['-C', str(self.root), 'landmarks', *args])
        return code, output.getvalue()

    def test_new_check_rename_and_ship_work_together(self) -> None:
        self.assertEqual(self.run_action('new', 'inn', 'The Inn', '--size', '7', '3', '7')[0], 0)
        code, output = self.run_action('check')
        self.assertEqual(code, 1, output)
        self.assertIn('no block at the anchor', output)
        self.assertEqual(self.run_action('ship')[0], 0)
        code, output = self.run_action('rename', 'inn', 'tavern')
        self.assertEqual(code, 0, output)
        self.assertIn('a.md', output)
        config = self.root / 'pack' / 'overrides' / 'config' / 'steadings'
        self.assertEqual(sorted(path.name for path in config.rglob('*.*')), ['tavern.json', 'tavern.nbt'])

    def test_build_check_fails_on_a_difference_and_build_saves_it(self) -> None:
        self.run_action('new', 'inn', 'The Inn', '--size', '3', '2', '3')
        place = self.root / 'places' / 'inn'
        (place / 'part.nbt').write_bytes((place / 'inn.nbt').read_bytes())
        steps = [{'part': 'part.nbt'}, {'margin': {'width': 1, 'block': 'minecraft:gravel'}}]
        (place / 'recipe.json').write_text(json.dumps({'steps': steps}), encoding='utf-8')
        self.assertEqual(self.run_action('build', '--check')[0], 1)
        self.assertEqual(self.run_action('build')[0], 0)
        self.assertEqual(self.run_action('build', '--check')[0], 0)

    def test_rename_changes_nothing_when_the_pack_cannot_be_shipped(self) -> None:
        self.run_action('new', 'inn', 'The Inn')
        stray = self.root / 'pack' / 'overrides' / 'config' / 'steadings' / 'landmarks' / 'gone.json'
        stray.parent.mkdir(parents=True)
        stray.write_text('{}', encoding='utf-8')
        self.assertEqual(self.run_action('rename', 'inn', 'tavern')[0], 1)
        self.assertTrue((self.root / 'places' / 'inn' / 'landmark.json').is_file())

    def test_new_refuses_an_existing_place(self) -> None:
        self.run_action('new', 'inn', 'The Inn')
        self.assertEqual(self.run_action('new', 'inn', 'Other')[0], 1)


if __name__ == '__main__':
    unittest.main()
