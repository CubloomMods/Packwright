import unittest

from packwright.integrations.equivalent_access import locator_shop
from tests.features.quests.fixtures import M


class Chapter:
    def quests(self) -> object:
        reward = M.Compass('a:b')
        return [M.Quest('q', 'Q', 'i', 0, 0, rewards=[reward, reward])]


class LocatorShopTests(unittest.TestCase):
    """Class LocatorShop behaves correctly"""

    def test_build_sells_each_target_once(self) -> None:
        shop = locator_shop.build([Chapter()], {'a:b': ('Place', 5)})
        self.assertEqual([(e['name'], e['price']) for e in shop['entries']], [('Place', 5)])

    def test_build_refuses_a_target_without_a_price(self) -> None:
        with self.assertRaises(KeyError):
            locator_shop.build([Chapter()], {})
