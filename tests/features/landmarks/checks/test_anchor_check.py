import unittest
from pathlib import Path

from packwright.features.landmarks.checks.anchor_check import AnchorCheck
from packwright.features.landmarks.model import BlockState, Landmark, Template


class AnchorCheckTests(unittest.TestCase):
    """Class AnchorCheck behaves correctly"""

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

    def test_problems_is_empty_for_a_block(self) -> None:
        self.assertEqual(AnchorCheck().problems(self.place(), self.flat()), [])

    def test_problems_names_air_and_missing_blocks(self) -> None:
        template = self.flat()
        template.put((2, 0, 2), BlockState('minecraft:air'))
        self.assertEqual(len(AnchorCheck().problems(self.place(), template)), 1)
        del template.blocks[(2, 0, 2)]
        self.assertEqual(len(AnchorCheck().problems(self.place(), template)), 1)


if __name__ == '__main__':
    unittest.main()
