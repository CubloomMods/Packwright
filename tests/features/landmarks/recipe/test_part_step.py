import unittest

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template
from packwright.features.landmarks.recipe.part_step import PartStep


class PartStepTests(unittest.TestCase):
    """Class PartStep behaves correctly"""

    def part(self) -> Template:
        """A one-block part."""
        part = Template((1, 1, 1))
        part.put((0, 0, 0), BlockState('minecraft:bricks'))
        return part

    def test_apply_places_the_part_and_grows_the_building(self) -> None:
        template = Template((0, 0, 0))
        PartStep(self.part(), (2, 0, 3), False).apply(template)
        self.assertEqual((template.size, list(template.blocks)), ((3, 1, 4), [(2, 0, 3)]))

    def test_apply_refuses_an_overlap_unless_told(self) -> None:
        template = Template((0, 0, 0))
        PartStep(self.part(), (0, 0, 0), False).apply(template)
        template.block_data[(0, 0, 0)] = {}
        with self.assertRaises(InvalidDataError):
            PartStep(self.part(), (0, 0, 0), False).apply(template)
        PartStep(self.part(), (0, 0, 0), True).apply(template)
        self.assertEqual(template.block_data, {})

    def test_apply_refuses_a_negative_position(self) -> None:
        with self.assertRaises(InvalidDataError):
            PartStep(self.part(), (-1, 0, 0), False).apply(Template((0, 0, 0)))


if __name__ == '__main__':
    unittest.main()
