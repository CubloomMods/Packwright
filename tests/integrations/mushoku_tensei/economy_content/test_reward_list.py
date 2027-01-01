import unittest
from unittest import mock

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access.reward import Reward
from packwright.integrations.mushoku_tensei.economy_content.reward_list import rewards

CONTENT = {
    'gifts': [{'id': 'first', 'rank': 'saint', 'item': 'm:staff', 'message': 'A staff.'}],
    'savings': [{'id': 'rich', 'message': 'Rich.', 'coins': 10, 'knowledge': 'gold'}],
}
SPELLS = [{'id': 'm:a', 'rank': 'saint'}, {'id': 'm:b', 'rank': 'king'}]


class RewardListTests(unittest.TestCase):
    """Class RewardList behaves correctly"""

    def test_a_gift_needs_a_spell_of_its_rank(self) -> None:
        first = rewards(CONTENT, SPELLS, None)['rewards'][0]
        self.assertEqual(first['requires'][0]['of'], ['m:a'])
        self.assertEqual(first['commands'], ['give %player% m:staff'])

    def test_a_watched_quest_is_tied_to_its_task(self) -> None:
        book = mock.Mock()
        book.watched_facts.return_value = {}
        book.watched_rewards.return_value = (Reward('quest_a', 'A', coins=1),)
        book.watched_tasks.return_value = {'quest_a': 'ABC'}
        written = rewards(CONTENT, SPELLS, book)['rewards']
        self.assertEqual([entry.get('task') for entry in written], [None, None, 'ABC'])

    def test_a_missing_part_of_the_content_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            rewards({'gifts': []}, SPELLS, None)


if __name__ == '__main__':
    unittest.main()
