import unittest

from packwright.integrations.mushoku_tensei.drops import (
    SCALES_PER_KILL,
    expected_code_drops,
    ranks_between,
)
from tests.integrations.mushoku_tensei.drops.fixtures import EMC


class ExpectedDropsTests(unittest.TestCase):
    """Class ExpectedDrops behaves correctly"""

    def test_a_goblin_is_worth_half_a_lesser_stone(self) -> None:
        self.assertEqual(expected_code_drops('goblin', {'min': 'E', 'max': 'E', 'shape': 'BIPED'}, EMC), 50_000)

    def test_a_rank_d_creature_drops_nothing_extra(self) -> None:
        self.assertEqual(expected_code_drops('x', {'min': 'D', 'max': 'D', 'shape': 'QUADRUPED'}, EMC), 0)

    def test_a_boar_rolls_between_d_and_b_equally(self) -> None:
        # D: 0, C: 400k, B: 400k
        self.assertAlmostEqual(
            expected_code_drops('terminate_boar', {'min': 'D', 'max': 'B', 'shape': 'QUADRUPED'}, EMC), 800_000 / 3
        )

    def test_a_dragon_adds_bones_and_scales(self) -> None:
        entry = {'min': 'A', 'max': 'A', 'shape': 'DRAGON'}
        expected = 1_500_000 + 2 * 800_000 + SCALES_PER_KILL['A'] * 1_500_000
        self.assertEqual(expected_code_drops('red_dragon', entry, EMC), expected)

    def test_an_f_rank_creature_drops_a_lesser_stone_half_the_time_like_an_e_rank_one(self) -> None:
        self.assertEqual(
            expected_code_drops('giant_tortoise', {'min': 'F', 'max': 'F', 'shape': 'QUADRUPED'}, EMC), 50_000
        )

    def test_a_dragon_of_a_low_rank_gets_bones_but_no_scales(self) -> None:
        self.assertEqual(
            expected_code_drops('red_dragon', {'min': 'D', 'max': 'D', 'shape': 'DRAGON'}, EMC), 2 * 800_000
        )

    def test_a_dragon_without_a_scale_item_adds_bones_only(self) -> None:
        self.assertEqual(expected_code_drops('mystery', {'min': 'D', 'max': 'D', 'shape': 'DRAGON'}, EMC), 2 * 800_000)

    def test_a_creature_that_is_not_a_dragon_drops_no_bones_or_scales(self) -> None:
        self.assertEqual(expected_code_drops('wyvern', {'min': 'D', 'max': 'D', 'shape': 'QUADRUPED'}, EMC), 0)

    def test_bones_count_for_every_rank_of_a_dragon_range(self) -> None:
        # D: bones only (1.6M); C: bones + greater stone + 1 scale
        c = 2 * 800_000 + 400_000 + SCALES_PER_KILL['C'] * 1_500_000
        self.assertAlmostEqual(
            expected_code_drops('wyvern', {'min': 'D', 'max': 'C', 'shape': 'DRAGON'}, EMC), (1_600_000 + c) / 2
        )

    def test_an_unknown_rank_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            ranks_between('X', 'B')
