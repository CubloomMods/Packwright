import unittest

from packwright.integrations.equivalent_access.rewards import Compass, Keepsake, Scroll, Sigil, Voucher
from packwright.integrations.ftbquests import snbt
from tests.features.quests.fake_chapter import M


class TypedSnbtTests(unittest.TestCase):
    """Class TypedSnbt behaves correctly"""

    def test_each_task_type_is_written_with_its_ftb_type(self) -> None:
        tasks = {
            'checkmark': M.Check(),
            'custom': M.Custom(),
            'advancement': M.Advancement('a:b'),
            'structure': M.Structure('a:b'),
            'biome': M.Biome('a:b'),
            'dimension': M.Dimension('a:b'),
        }
        for kind, task in tasks.items():
            self.assertIn('type: "%s"' % kind, snbt.task_snbt(task, 'T'), kind)

    def test_each_mod_reward_is_written_as_an_item_with_its_component(self) -> None:
        rewards = [
            (Voucher(500), '"equivalent_access:emc": 500L'),
            (Scroll('s'), '"equivalent_access:set": "s"'),
            (Keepsake('g'), '"equivalent_access:story": "g"'),
            (Compass('a:b'), '"equivalent_access:locate": "a:b"'),
            (Sigil('a:b'), '"equivalent_access:summon": "a:b"'),
        ]
        for reward, component in rewards:
            self.assertIn(component, snbt.reward_snbt(reward, 'R'))

    def test_an_unknown_task_or_reward_raises(self) -> None:
        with self.assertRaises(NotImplementedError):
            snbt.task_snbt(object(), 'T')
        with self.assertRaises(NotImplementedError):
            snbt.reward_snbt(object(), 'R')
