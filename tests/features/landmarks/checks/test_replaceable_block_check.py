import unittest
from pathlib import Path

from packwright.features.landmarks.checks.replaceable_block_check import ReplaceableBlockCheck
from packwright.features.landmarks.model import BlockState, Landmark, Template


class ReplaceableBlockCheckTests(unittest.TestCase):
    """Class ReplaceableBlockCheck behaves correctly"""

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

    def test_problems_is_empty_without_the_refused_blocks(self) -> None:
        self.assertEqual(ReplaceableBlockCheck(['minecraft:stone']).problems(self.place(), self.flat()), [])

    def test_problems_counts_each_refused_block(self) -> None:
        template = self.flat()
        template.put((1, 1, 1), BlockState('minecraft:stone'))
        self.assertIn(
            '1 blocks of minecraft:stone',
            ReplaceableBlockCheck(['minecraft:stone']).problems(self.place(), template)[0],
        )


if __name__ == '__main__':
    unittest.main()
