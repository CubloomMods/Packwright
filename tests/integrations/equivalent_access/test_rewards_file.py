"""Tests for the Equivalent Access rewards file."""

import unittest
from dataclasses import replace

from packwright.integrations.equivalent_access.reward import Reward
from packwright.integrations.equivalent_access.rewards_file import rewards_file

RICH = Reward('rich', 'Well done.', coins=100, knowledge='gems')


class RewardsFileTests(unittest.TestCase):
    """Class RewardsFile behaves correctly"""

    def test_only_what_a_reward_uses_is_written(self) -> None:
        """A coin reward and a condition reward carry their own keys."""
        spell = Reward('spell', 'Learned.', requires=[{'known': 'spells', 'count': 1, 'of': ['a:b']}], commands=['x'])
        written = rewards_file([RICH, spell], {'spells': 'path'})
        self.assertEqual(
            written['rewards'],
            [
                {'id': 'rich', 'message': 'Well done.', 'stat': 'coins', 'coins': 100, 'knowledge': 'gems'},
                {'id': 'spell', 'message': 'Learned.', 'requires': [dict(spell.requires[0])], 'commands': ['x']},
            ],
        )

    def test_mistakes_are_refused(self) -> None:
        """Repeats, bad thresholds, unknown stats and unreadable conditions all raise."""
        for rewards in (
            [RICH, RICH],
            [replace(RICH, coins=0)],
            [replace(RICH, stat='fame')],
            [replace(RICH, coins=-100)],
            [replace(RICH, coins=1.5)],
            [replace(RICH, requires=[{'fact': 'spells', 'known': 'ghost'}])],
            [replace(RICH, requires=[{'fact': 'ghost', 'min': 1}])],
        ):
            with self.subTest(rewards=rewards), self.assertRaises(ValueError):
                rewards_file(rewards, {'spells': 'path'})


if __name__ == '__main__':
    unittest.main()
