import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.creature_list import creatures


class CreatureListTests(unittest.TestCase):
    """Class CreatureList behaves correctly"""

    def test_each_creature_takes_its_groups_milestones(self) -> None:
        group = {'creatures': ['m:a', 'm:b'], 'boss': True, 'milestones': [{'name': 'H', 'kills': 2, 'coins': 3}]}
        found = creatures({'groups': [group]})
        self.assertEqual([(c.id, c.boss, c.milestones[0].kills) for c in found], [('m:a', True, 2), ('m:b', True, 2)])

    def test_a_group_with_no_milestones_field_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            creatures({'groups': [{'creatures': ['m:a'], 'boss': False}]})


if __name__ == '__main__':
    unittest.main()
