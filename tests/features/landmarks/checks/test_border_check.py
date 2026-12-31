import unittest
from dataclasses import replace
from pathlib import Path

from packwright.features.landmarks.checks.border_check import BorderCheck
from packwright.features.landmarks.model import BlockState, Landmark, Template


class BorderCheckTests(unittest.TestCase):
    """Class BorderCheck behaves correctly"""

    def place(self, radius: int = 48, loot: tuple = (), residents: tuple = ()) -> Landmark:
        """A place with its anchor in the middle."""
        return Landmark('inn', 'Inn', Path('inn.nbt'), (2, 0, 2), residents, loot, radius)

    def flat(self) -> Template:
        """A 5 by 3 by 5 stone-brick floor with air above."""
        template = Template((5, 3, 5))
        for x in range(5):
            for z in range(5):
                for y in range(3):
                    template.put((x, y, z), BlockState('minecraft:air' if y else 'minecraft:stone_bricks'))
        return template

    def test_problems_is_empty_for_a_flat_edge(self) -> None:
        self.assertEqual(BorderCheck(2).problems(self.place(), self.flat()), [])

    def test_problems_counts_walls_gaps_and_missing_ground(self) -> None:
        template = self.flat()
        template.put((0, 1, 0), BlockState('minecraft:bricks'))
        del template.blocks[(4, 2, 4)]
        del template.blocks[(0, 0, 4)]
        self.assertIn('3 columns', BorderCheck(1).problems(self.place(), template)[0])

    def test_problems_ignores_what_stands_inside_the_margin(self) -> None:
        template = self.flat()
        template.put((2, 1, 2), BlockState('minecraft:bricks'))
        self.assertEqual(BorderCheck(2).problems(self.place(), template), [])

    def test_problems_reads_the_ground_of_a_sunk_building_from_its_second_layer(self) -> None:
        template = self.flat()
        for x in range(5):
            for z in range(5):
                template.put((x, 1, z), BlockState('minecraft:grass_block'))
        sunk = replace(self.place(), y_offset=-1)
        self.assertEqual(BorderCheck(2).problems(sunk, template), [])
        self.assertIn('16 columns', BorderCheck(1).problems(self.place(), template)[0])

    def test_problems_counts_a_trench_beside_a_sunk_building(self) -> None:
        sunk = replace(self.place(), y_offset=-1)
        self.assertIn('16 columns', BorderCheck(1).problems(sunk, self.flat())[0])


if __name__ == '__main__':
    unittest.main()
