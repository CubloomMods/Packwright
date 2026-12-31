import tempfile
import unittest
from pathlib import Path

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


if __name__ == '__main__':
    unittest.main()
