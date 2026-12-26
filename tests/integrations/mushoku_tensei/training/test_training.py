import unittest

from tests.integrations.mushoku_tensei.training.fixtures import prices


class TrainingTests(unittest.TestCase):
    """Class Training behaves correctly"""

    def test_price_is_the_margin_of_the_expected_loot(self) -> None:
        self.assertEqual(prices().price('wolf'), 100)

    def test_price_never_drops_below_the_floor_and_bounty_adds_up_kill_rewards(self) -> None:
        self.assertEqual((prices().price('nothing'), prices().bounty('wolf')), (5, 900))
