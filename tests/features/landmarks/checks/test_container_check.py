import unittest
from pathlib import Path

from packwright.features.landmarks.checks.container_check import ContainerCheck
from packwright.features.landmarks.model import BlockState, Landmark, LootSlot, Template


class ContainerCheckTests(unittest.TestCase):
    """Class ContainerCheck behaves correctly"""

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

    def test_problems_is_empty_when_containers_and_loot_agree(self) -> None:
        template = self.flat()
        template.put((1, 1, 1), BlockState('minecraft:barrel'))
        place = self.place(loot=(LootSlot('food', 'a:b', ((1, 1, 1),)),))
        self.assertEqual(ContainerCheck().problems(place, template), [])

    def test_problems_names_both_kinds_of_mismatch(self) -> None:
        template = self.flat()
        template.put((3, 1, 3), BlockState('minecraft:chest'))
        place = self.place(loot=(LootSlot('food', 'a:b', ((1, 1, 1),)),))
        self.assertEqual(len(ContainerCheck().problems(place, template)), 2)


if __name__ == '__main__':
    unittest.main()
