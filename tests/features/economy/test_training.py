import unittest

from packwright.features.economy.training import TrainingPrices
from packwright.shared.emc_values import EmcValues
from tests.features.quests.fixtures import M


class Chapter:
    def quests(self) -> object:
        return [M.Quest('q', 'Q', 'minecraft:stone', 0, 0, tasks=[M.Kill('m:wolf')], rewards=[M.Voucher(900)])]


def prices(**extra: object) -> object:
    loot = {'m:wolf': [{'rolls': 1, 'entries': [{'item': 'a:x', 'weight': 1, 'min': 2, 'max': 2}]}]}
    return TrainingPrices(
        [Chapter()], 5, 0.5, 1.0, loot, EmcValues({'a:x': 100}), code_drops=lambda *a: 0, namespace='m:', **extra
    )


class TrainingTests(unittest.TestCase):
    """Class Training behaves correctly"""

    def test_price_is_the_margin_of_the_expected_loot(self) -> None:
        self.assertEqual(prices().price('wolf'), 100)

    def test_price_never_drops_below_the_floor_and_bounty_adds_up_kill_rewards(self) -> None:
        self.assertEqual((prices().price('nothing'), prices().bounty('wolf')), (5, 900))
