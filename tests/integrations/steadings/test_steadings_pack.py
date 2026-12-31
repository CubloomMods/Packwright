import json
import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.integrations.minecraft.template_file import TemplateFile
from packwright.integrations.steadings.steadings_pack import SteadingsPack
from packwright.integrations.steadings.steadings_places import SteadingsPlaces


class SteadingsPackTests(unittest.TestCase):
    """Class SteadingsPack behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.place = self.root / 'places' / 'inn'
        (self.place / 'loot').mkdir(parents=True)
        (self.place / 'inn.nbt').write_bytes(b'building')
        (self.place / 'loot' / 'food.json').write_bytes(b'{}\r\n')
        self.write('steadings:inn/food')
        self.pack = SteadingsPack(SteadingsPlaces(self.root / 'places', TemplateFile()), self.root / 'overrides')

    def write(self, table: str) -> None:
        """Saves the landmark file with one loot slot on the given table."""
        data = {
            'name': 'Inn',
            'template': 'inn.nbt',
            'anchor': {'at': [1, 2, 3]},
            'residents': {'host': {'entity': 'minecraft:villager', 'at': [[4, 1, 4]]}},
            'loot': {'food': {'table': table, 'at': [[2, 1, 2]]}},
            'noMonsterSpawns': 48,
        }
        (self.place / 'landmark.json').write_text(json.dumps(data), encoding='utf-8')

    def test_wanted_maps_every_file_of_a_place(self) -> None:
        files = self.pack.wanted('inn')
        config = self.root / 'overrides' / 'config' / 'steadings'
        self.assertEqual(
            sorted(path.relative_to(config).as_posix() for path in files),
            ['landmarks/inn.json', 'loot_tables/inn/food.json', 'templates/inn.nbt'],
        )
        self.assertEqual(files[config / 'loot_tables' / 'inn' / 'food.json'], b'{}\n')

    def test_wanted_rejects_a_loot_table_without_a_file(self) -> None:
        for table in (
            'steadings:inn/gold',
            'steadings:other/food',
            'minecraft:inn/food',
            'steadings:inn/rooms/food',
            'steadings:food',
            'steadings:inn/food.json',
            'steadings:inn/Food',
        ):
            self.write(table)
            with self.assertRaises(InvalidDataError):
                self.pack.wanted('inn')

    def test_present_names_the_place_of_each_shipped_file(self) -> None:
        for path, content in self.pack.wanted('inn').items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.assertEqual(set(self.pack.present().values()), {'inn'})
        self.assertEqual(len(self.pack.present()), 3)

    def test_load_reads_the_slots_and_positions(self) -> None:
        landmark = SteadingsPlaces(self.root / 'places', TemplateFile()).load('inn')
        self.assertEqual((landmark.anchor, landmark.no_monster_spawns, landmark.y_offset), ((1, 2, 3), 48, 0))
        self.assertEqual(landmark.residents[0].positions, ((4, 1, 4),))

    def test_load_reads_the_vertical_offset(self) -> None:
        path = self.place / 'landmark.json'
        data = json.loads(path.read_text(encoding='utf-8')) | {'yOffset': -1}
        path.write_text(json.dumps(data), encoding='utf-8')
        self.assertEqual(SteadingsPlaces(self.root / 'places', TemplateFile()).load('inn').y_offset, -1)

    def test_load_rejects_a_missing_building_or_field(self) -> None:
        (self.place / 'inn.nbt').unlink()
        with self.assertRaises(InvalidDataError):
            SteadingsPlaces(self.root / 'places', TemplateFile()).load('inn')
        (self.place / 'landmark.json').write_text('{}', encoding='utf-8')
        with self.assertRaises(InvalidDataError):
            SteadingsPlaces(self.root / 'places', TemplateFile()).load('inn')


if __name__ == '__main__':
    unittest.main()
