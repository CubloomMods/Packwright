"""Tests for the Equivalent Access Chronicle file."""

import unittest
from dataclasses import replace

from packwright.integrations.equivalent_access.stories_file import stories_file
from packwright.integrations.equivalent_access.story import Story

FARM = Story('farm', 'Farm', 'a:wheat', 100, 4, 'a:farm', tiers=((10, 25, 240),))


class StoriesFileTests(unittest.TestCase):
    """Class StoriesFile behaves correctly"""

    def test_removed_stories_come_before_the_new_ones(self) -> None:
        """Each removal is one entry, and a story carries its tiers."""
        entries = stories_file([FARM], ['old'])['stories']
        assert isinstance(entries, list)
        self.assertEqual(entries[0], {'id': 'old', 'remove': True})
        self.assertEqual((entries[1]['baseCost'], entries[1]['incomePerMinute']), (100, 4))
        self.assertEqual(entries[1]['tiers'], [{'at': 10, 'percent': 25, 'capMinutes': 240}])

    def test_mistakes_are_refused(self) -> None:
        """A reused id, an empty story, no growth and a refused tier all raise."""
        for stories, removed in (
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
            with self.subTest(stories=stories, removed=removed), self.assertRaises(ValueError):
                stories_file(stories, removed)


if __name__ == '__main__':
    unittest.main()
