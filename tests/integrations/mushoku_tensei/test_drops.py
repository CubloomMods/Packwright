import unittest

from packwright.integrations.mushoku_tensei.drops import (
    DRAGON_BONE,
    GREATER,
    HIGH,
    LESSER,
    RANK_ORDER,
    SCALES_PER_KILL,
    code_drop_chances,
    expected_code_drops,
    ranks_between,
    stone_drop,
)
from packwright.shared.emc_values import EmcValues

EMC = EmcValues(
    {
        LESSER: 100_000,
        GREATER: 400_000,
        HIGH: 1_500_000,
        DRAGON_BONE: 800_000,
        'mushoku_tensei:dragon_scale_red': 1_500_000,
        'mushoku_tensei:dragon_scale_wyvern': 1_500_000,
    }
)


class StoneRulesTests(unittest.TestCase):
    """Class StoneRules behaves correctly"""

    def test_each_rank_band_drops_what_the_mod_drops(self) -> None:
        self.assertEqual(
            [stone_drop(r) for r in 'SABCDEF'],
            [(HIGH, 1.0), (HIGH, 1.0), (GREATER, 1.0), (GREATER, 1.0), None, (LESSER, 0.5), (LESSER, 0.5)],
        )

    def test_every_rank_is_covered(self) -> None:
        self.assertEqual(RANK_ORDER, tuple('FEDCBAS'))

    def test_a_range_is_inclusive_and_order_independent(self) -> None:
        self.assertEqual(ranks_between('D', 'B'), ('D', 'C', 'B'))
        self.assertEqual(ranks_between('B', 'D'), ('D', 'C', 'B'))
        self.assertEqual(ranks_between('E', 'E'), ('E',))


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


if __name__ == '__main__':
    unittest.main()
