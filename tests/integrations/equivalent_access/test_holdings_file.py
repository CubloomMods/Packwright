"""Tests for the Equivalent Access Estate file."""

import unittest
from dataclasses import replace

from packwright.integrations.equivalent_access.holding import Holding
from packwright.integrations.equivalent_access.holdings_file import holdings_file

FARM = Holding('farm', 'Farm', 'a:wheat', 100, 4, 'a:farm', tiers=((10, 25, 240),))


class HoldingsFileTests(unittest.TestCase):
    """Class HoldingsFile behaves correctly"""

    def test_removed_holdings_come_before_the_new_ones(self) -> None:
        """Each removal is one entry, and a holding carries its tiers."""
        entries = holdings_file([FARM], ['old'])['holdings']
        assert isinstance(entries, list)
        self.assertEqual(entries[0], {'id': 'old', 'remove': True})
        self.assertEqual((entries[1]['baseCost'], entries[1]['incomePerMinute']), (100, 4))
        self.assertEqual(entries[1]['tiers'], [{'at': 10, 'percent': 25, 'capMinutes': 240}])

    def test_mistakes_are_refused(self) -> None:
        """A reused id, an empty holding, no growth and a refused tier all raise."""
        for holdings, removed in (
            ([FARM, FARM], []),
            ([FARM], ['farm']),
            ([replace(FARM, base_cost=0)], []),
            ([replace(FARM, income_per_minute=0)], []),
            ([replace(FARM, max_owned=0)], []),
            ([replace(FARM, cost_growth=0)], []),
            ([replace(FARM, tiers=((0, 25, 240),))], []),
            ([replace(FARM, tiers=((10, -1, 240),))], []),
            ([replace(FARM, tiers=((10, 25, 0),))], []),
        ):
            with self.subTest(holdings=holdings, removed=removed), self.assertRaises(ValueError):
                holdings_file(holdings, removed)


if __name__ == '__main__':
    unittest.main()
