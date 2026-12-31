import unittest
from pathlib import Path

from packwright.features.landmarks.checks.resident_check import ResidentCheck
from packwright.features.landmarks.model import BlockState, Landmark, ResidentSlot, Template


class ResidentCheckTests(unittest.TestCase):
    """Class ResidentCheck behaves correctly"""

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

    def resident(self, at: tuple) -> Landmark:
        """A place with one resident."""
        return self.place(residents=(ResidentSlot('host', 'minecraft:villager', (at,)),))

    def test_problems_is_empty_on_a_floor_with_a_carpet(self) -> None:
        template = self.flat()
        template.put((1, 1, 1), BlockState('minecraft:red_carpet'))
        self.assertEqual(ResidentCheck().problems(self.resident((1, 1, 1)), template), [])

    def test_problems_names_a_resident_in_a_block_or_over_nothing(self) -> None:
        template = self.flat()
        template.put((1, 2, 1), BlockState('minecraft:bricks'))
        self.assertIn('inside', ResidentCheck().problems(self.resident((1, 1, 1)), template)[0])
        template.put((3, 0, 3), BlockState('minecraft:air'))
        self.assertIn('no floor', ResidentCheck().problems(self.resident((3, 1, 3)), template)[0])

    def test_problems_names_a_resident_over_an_unlisted_floor(self) -> None:
        template = self.flat()
        del template.blocks[(3, 0, 3)]
        self.assertIn('no floor', ResidentCheck().problems(self.resident((3, 1, 3)), template)[0])

    def test_problems_names_a_resident_on_the_bottom_layer(self) -> None:
        template = self.flat()
        template.put((1, 0, 1), BlockState('minecraft:air'))
        self.assertIn('no floor', ResidentCheck().problems(self.resident((1, 0, 1)), template)[0])


if __name__ == '__main__':
    unittest.main()
