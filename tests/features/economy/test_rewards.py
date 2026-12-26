import unittest
from types import SimpleNamespace

from packwright.features.economy.model import ChapterWindow
from packwright.features.economy.rewards import RewardSchedule
from packwright.shared.emc_values import EmcValues
from tests.features.quests.fake_chapter import FakeChapter

GENERATORS = (SimpleNamespace(id='workshop'),)


class RewardsTests(unittest.TestCase):
    """Class Rewards behaves correctly"""

    def schedule(self, windows: dict | None) -> object:
        """The reward schedule of a made-up chapter with the given time windows."""
        return RewardSchedule([FakeChapter()], EmcValues({'minecraft:stone': 3}), GENERATORS, windows)

    def test_vouchers_and_items_are_paid_inside_the_window(self) -> None:
        events = self.schedule({'demo': ChapterWindow(2, 10)}).events()
        self.assertEqual([(e.kind, e.emc) for e in events], [('voucher', 500), ('item', 6)])
        self.assertTrue(all(2 <= e.hour <= 12 for e in events))

    def test_a_paying_chapter_without_a_window_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.schedule({}).events()
