import unittest
from pathlib import Path

from packwright.features.landmarks.checks.monster_radius_check import MonsterRadiusCheck
from packwright.features.landmarks.model import BlockState, Landmark, Template


class MonsterRadiusCheckTests(unittest.TestCase):
    """Class MonsterRadiusCheck behaves correctly"""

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

    def test_problems_is_empty_for_the_asked_radius(self) -> None:
        self.assertEqual(MonsterRadiusCheck(48).problems(self.place(48), self.flat()), [])

    def test_problems_names_another_radius(self) -> None:
        self.assertEqual(MonsterRadiusCheck(48).problems(self.place(0), self.flat()), ['noMonsterSpawns is 0, not 48'])


if __name__ == '__main__':
    unittest.main()
