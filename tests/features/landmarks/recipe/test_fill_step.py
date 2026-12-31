import unittest

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template
from packwright.features.landmarks.recipe.fill_step import FillStep


class FillStepTests(unittest.TestCase):
    """Class FillStep behaves correctly"""

    def test_apply_fills_both_ends(self) -> None:
        template = Template((3, 1, 1))
        FillStep((0, 0, 0), (1, 0, 0), BlockState('minecraft:gravel')).apply(template)
        self.assertEqual(sorted(template.blocks), [(0, 0, 0), (1, 0, 0)])

    def test_apply_refuses_an_empty_or_outside_box(self) -> None:
        for start, end in (((1, 0, 0), (0, 0, 0)), ((0, 0, 0), (3, 0, 0))):
            with self.assertRaises(InvalidDataError):
                FillStep(start, end, BlockState('minecraft:gravel')).apply(Template((3, 1, 1)))


if __name__ == '__main__':
    unittest.main()
