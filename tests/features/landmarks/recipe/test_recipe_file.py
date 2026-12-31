import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template
from packwright.features.landmarks.recipe.builder import Builder
from packwright.features.landmarks.recipe.recipe_file import RecipeFile


class RecipeFileTests(unittest.TestCase):
    """Class RecipeFile behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'recipe.json'
        part = Template((1, 1, 1))
        part.put((0, 0, 0), BlockState('minecraft:bricks'))
        self.templates = Mock(**{'read.return_value': part})

    def read(self, data: object) -> list:
        """Saves a recipe and reads it."""
        self.path.write_text(json.dumps(data), encoding='utf-8')
        return RecipeFile(self.templates).read(self.path)

    def test_read_gives_steps_that_build_the_recipe(self) -> None:
        steps = self.read(
            {
                'steps': [
                    {'part': 'parts/a.nbt'},
                    {'margin': {'width': 1, 'block': 'minecraft:gravel'}},
                    {'fill': {'from': [0, 0, 0], 'to': [0, 0, 0], 'block': 'minecraft:sand'}},
                ]
            }
        )
        template = Builder(steps).build()
        self.templates.read.assert_called_once_with(self.path.parent / 'parts' / 'a.nbt')
        self.assertEqual(template.size, (3, 1, 3))
        self.assertEqual(template.block((0, 0, 0)).name, 'minecraft:sand')
        self.assertEqual(template.block((1, 0, 1)).name, 'minecraft:bricks')

    def test_read_rejects_what_is_not_a_recipe(self) -> None:
        for data in ({}, {'steps': [{'paint': 1}]}, {'steps': [{'margin': {}}]}, []):
            with self.assertRaises(InvalidDataError):
                self.read(data)

    def test_read_rejects_bad_positions_widths_and_no_steps(self) -> None:
        for step in ({'part': 'a.nbt', 'at': [1, 2]}, {'margin': {'width': '2', 'block': 'a:b'}}):
            with self.assertRaises(InvalidDataError):
                self.read({'steps': [step]})
        with self.assertRaises(InvalidDataError):
            self.read({'steps': []})


if __name__ == '__main__':
    unittest.main()
