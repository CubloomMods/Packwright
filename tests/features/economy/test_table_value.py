import unittest

from packwright.features.economy.table_value import table_value
from packwright.shared.emc_values import EmcValues


class TableValueTests(unittest.TestCase):
    """Class TableValue behaves correctly"""

    POOL = {'rolls': 1, 'entries': [{'item': 'a:fang', 'weight': 1, 'min': 2, 'max': 2}]}

    def test_a_pool_is_worth_what_it_rolls(self) -> None:
        self.assertEqual(table_value([self.POOL], EmcValues({'a:fang': 100})), 200)

    def test_a_chance_lowers_what_a_pool_is_worth(self) -> None:
        self.assertEqual(table_value([{**self.POOL, 'chance': 0.5}], EmcValues({'a:fang': 100})), 100)


if __name__ == '__main__':
    unittest.main()
