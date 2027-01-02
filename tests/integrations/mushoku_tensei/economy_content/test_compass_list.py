import json
import tempfile
import unittest
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.compass_list import compass_file, treasures

CONTENT = {
    'mod': 'm',
    'landmarks': {'hall': {'price': 5, 'danger': 1, 'description': 'A hall.'}},
    'places': {
        'camp': {
            'name': 'Camp',
            'structures': ['m:camp'],
            'price': 3,
            'category': 'villages',
            'danger': 0,
            'residents': [],
            'description': 'A camp.',
        }
    },
    'icons': {'categories': {}},
}


class CompassListTests(unittest.TestCase):
    """Class CompassList behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.places = Path(scratch.name)
        (self.places / 'hall' / 'loot').mkdir(parents=True)

    def landmark(self, residents: list[str]) -> None:
        """The landmark file of the hall."""
        data = {'name': 'Hall', 'residents': {str(i): {'entity': e} for i, e in enumerate(residents)}}
        (self.places / 'hall' / 'landmark.json').write_text(json.dumps(data), encoding='utf-8')

    def test_landmarks_are_found_by_command_and_places_by_structure(self) -> None:
        self.landmark(['minecraft:villager', 'm:hero'])
        hall, camp = compass_file(CONTENT, self.places)['places']
        self.assertEqual(hall['command'], 'steadings locate steadings:hall')
        self.assertEqual(hall['residents'], ['m:hero', 'minecraft:villager'])
        self.assertEqual(camp['structures'], ['m:camp'])

    def test_a_missing_landmark_file_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            compass_file(CONTENT, self.places)

    def test_the_treasure_chest_comes_first_and_only_six_items_show(self) -> None:
        tables = {
            'bread': [{'name': f'minecraft:i{i}'} for i in range(6)],
            'treasure': [{'name': 'minecraft:gold'}, {'type': 'minecraft:empty'}],
        }
        for name, entries in tables.items():
            path = self.places / 'hall' / 'loot' / f'{name}.json'
            path.write_text(json.dumps({'pools': [{'entries': entries}]}), encoding='utf-8')
        shown = treasures('m', self.places / 'hall' / 'loot')
        self.assertEqual(shown, ('minecraft:gold', *(f'minecraft:i{i}' for i in range(5))))


if __name__ == '__main__':
    unittest.main()
