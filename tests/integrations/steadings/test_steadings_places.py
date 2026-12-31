import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.integrations.minecraft.template_file import TemplateFile
from packwright.integrations.steadings.steadings_places import SteadingsPlaces


class SteadingsPlacesTests(unittest.TestCase):
    """Class SteadingsPlaces behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.places = SteadingsPlaces(self.root, TemplateFile())
        self.places.create('inn', 'The Inn', (5, 3, 4), 48)

    def test_create_saves_a_loadable_place_on_flat_ground(self) -> None:
        landmark = self.places.load('inn')
        template = TemplateFile().read(landmark.template)
        self.assertEqual((landmark.name, landmark.anchor, landmark.no_monster_spawns), ('The Inn', (2, 1, 2), 48))
        self.assertEqual(template.block((4, 0, 3)).name, 'minecraft:grass_block')
        self.assertEqual(template.block((4, 2, 3)).name, 'minecraft:air')

    def test_rename_moves_the_folder_building_and_loot_ids(self) -> None:
        path = self.root / 'inn' / 'landmark.json'
        path.write_text(
            path.read_text(encoding='utf-8').replace(
                '"loot": {}', '"loot": {"a": {"table": "steadings:inn/a", "at": []}}'
            ),
            encoding='utf-8',
        )
        self.places.rename('inn', 'tavern')
        landmark = self.places.load('tavern')
        self.assertEqual(self.places.ids(), ['tavern'])
        self.assertEqual((landmark.template.name, landmark.loot[0].table), ('tavern.nbt', 'steadings:tavern/a'))
        self.assertEqual(landmark.name, 'The Inn')

    def test_rename_leaves_the_place_as_it_was_when_the_new_folder_exists(self) -> None:
        (self.root / 'tavern').mkdir()
        with self.assertRaises(InvalidDataError):
            self.places.rename('inn', 'tavern')
        self.assertEqual(self.places.load('inn').template.name, 'inn.nbt')

    def test_load_rejects_a_bad_position_or_building_name(self) -> None:
        path = self.root / 'inn' / 'landmark.json'
        text = path.read_text(encoding='utf-8')
        for changed in (
            text.replace('"inn.nbt"', '"other.nbt"'),
            text.replace('"anchor": {', '"anchor": {"at": [1], "was": {'),
        ):
            path.write_text(changed.replace('"at": [1], "was": {', '"was": {'), encoding='utf-8')
            with self.assertRaises(InvalidDataError):
                self.places.load('inn')

    def test_create_rejects_an_empty_or_huge_size(self) -> None:
        for size in ((0, 1, 1), (1, 257, 1)):
            with self.assertRaises(InvalidDataError):
                self.places.create('mill', 'Mill', size, 48)
        self.assertFalse((self.root / 'mill').exists())


if __name__ == '__main__':
    unittest.main()
