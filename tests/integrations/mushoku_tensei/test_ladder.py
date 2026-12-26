import unittest
from types import SimpleNamespace

from packwright.integrations.mushoku_tensei.ladder import build_ranks, first_spell_stipend, path_cost

NATIVES = (
    SimpleNamespace(name='low', proficiency=0, knowledge=10),
    SimpleNamespace(name='mid', proficiency=5, knowledge=30),
)
PRICES = (
    SimpleNamespace(name='low', per_knowledge=2, spell_price=100),
    SimpleNamespace(name='mid', per_knowledge=3, spell_price=500),
)


class LadderTests(unittest.TestCase):
    """Class Ladder behaves correctly"""

    def test_build_ranks_charges_study_from_the_previous_threshold(self) -> None:
        low, mid = build_ranks(NATIVES, PRICES)
        self.assertEqual((low.study_total, mid.previous_knowledge, mid.study_total), (20, 10, 60))

    def test_build_ranks_needs_a_price_for_every_rank(self) -> None:
        with self.assertRaises(KeyError):
            build_ranks(NATIVES, PRICES[:1])

    def test_study_price_charges_only_what_is_missing(self) -> None:
        mid = build_ranks(NATIVES, PRICES)[1]
        self.assertEqual((mid.study_price(20), mid.study_price(30)), (30, 0))

    def test_stipend_and_path_cost_add_study_and_one_spell(self) -> None:
        ranks = build_ranks(NATIVES, PRICES)
        self.assertEqual(first_spell_stipend(ranks), 120)
        self.assertEqual(path_cost(ranks, 1, schools=2), 2 * (20 + 60 + 500))
