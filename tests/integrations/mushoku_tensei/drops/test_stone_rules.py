import unittest

from packwright.integrations.mushoku_tensei.drops import (
    GREATER,
    HIGH,
    LESSER,
    RANK_ORDER,
    ranks_between,
    stone_drop,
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
