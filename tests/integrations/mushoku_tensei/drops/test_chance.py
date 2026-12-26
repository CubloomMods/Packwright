import unittest

from packwright.integrations.mushoku_tensei.drops import (
    DRAGON_BONE,
    GREATER,
    HIGH,
    LESSER,
    code_drop_chances,
)


class ChanceTests(unittest.TestCase):
    """Class Chance behaves correctly"""

    def test_a_goblin_drops_a_lesser_stone_half_the_time(self) -> None:
        self.assertEqual(code_drop_chances('goblin', {'min': 'E', 'max': 'E', 'shape': 'BIPED'}), {LESSER: 0.5})

    def test_a_rank_d_creature_has_no_code_drops(self) -> None:
        self.assertEqual(code_drop_chances('x', {'min': 'D', 'max': 'D', 'shape': 'QUADRUPED'}), {})

    def test_a_range_splits_the_chance_over_its_ranks(self) -> None:
        chances = code_drop_chances('terminate_boar', {'min': 'D', 'max': 'B', 'shape': 'QUADRUPED'})
        self.assertEqual(list(chances), [GREATER])
        self.assertAlmostEqual(chances[GREATER], 2 / 3)

    def test_a_dragon_always_drops_bone_and_its_scale_from_rank_c_up(self) -> None:
        chances = code_drop_chances('red_dragon', {'min': 'A', 'max': 'A', 'shape': 'DRAGON'})
        self.assertEqual(chances, {HIGH: 1.0, DRAGON_BONE: 1.0, 'mushoku_tensei:dragon_scale_red': 1.0})
        low = code_drop_chances('red_dragon', {'min': 'D', 'max': 'D', 'shape': 'DRAGON'})
        self.assertEqual(low, {DRAGON_BONE: 1.0})
