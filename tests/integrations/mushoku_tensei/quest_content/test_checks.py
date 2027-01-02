import unittest

from packwright.core.content_error import ContentError
from packwright.features.quests import model
from packwright.integrations.mushoku_tensei.quest_content import checks


class ChecksTests(unittest.TestCase):
    """Class Checks behaves correctly"""

    def test_a_check_the_game_can_do_becomes_its_task(self) -> None:
        self.assertEqual(checks.task({'kill': 'minecraft:zombie', 'count': 3}), model.Kill('minecraft:zombie', 3))

    def test_saved_data_becomes_a_custom_task_with_a_condition(self) -> None:
        check = {'practice': 'water', 'points': 100}
        self.assertEqual(checks.task(check), model.Custom())
        self.assertEqual(checks.condition(check), {'fact': 'water_proficiency', 'min': 100, 'label': 'Water practice'})

    def test_a_native_check_has_no_condition(self) -> None:
        self.assertIsNone(checks.condition({'item': 'minecraft:book'}))

    def test_an_unknown_check_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            checks.task({'dance': 1})

    def test_two_checks_in_one_are_refused(self) -> None:
        with self.assertRaises(ContentError):
            checks.kind({'item': 'a', 'kill': 'b'})

    def test_a_number_that_is_not_one_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            checks.task({'kill': 'minecraft:zombie', 'count': 'three'})

    def test_each_native_check_has_its_task(self) -> None:
        self.assertEqual(checks.task({'stat': 'm:jumps', 'value': 5}), model.Stat('m:jumps', 5))
        self.assertEqual(checks.task({'place': 'm:hall'}), model.Structure('m:hall'))
        self.assertEqual(checks.task({'biome': 'm:taiga'}), model.Biome('m:taiga'))
        self.assertEqual(checks.task({'item': 'm:book'}), model.Item('m:book', 1))

    def test_each_saved_check_reads_its_fact(self) -> None:
        wanted = {
            'spells': {'spells': ['m:a']},
            'skills': {'skills': ['m:a']},
            'sword_techniques': {'technique': 'm:a'},
            'story_farm': {'story': 'farm'},
            'guild_rank': {'guild': 'rank', 'min': 2, 'label': 'Rank'},
            'touki_active': {'touki': 'active', 'min': 1, 'label': 'Aura'},
        }
        for fact, check in wanted.items():
            with self.subTest(fact=fact):
                condition = checks.condition(check)
                assert condition is not None
                self.assertEqual(condition.get('fact') or condition.get('known'), fact)
                self.assertTrue(checks.path(fact).startswith('neoforge:attachments.'))

    def test_a_check_with_no_word_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            checks.kind({'count': 2})

    def test_a_missing_or_wrong_value_is_refused(self) -> None:
        for check in ({'practice': 'water'}, {'kill': 'm:a', 'count': True}, {'skills': 'm:a'}):
            with self.subTest(check=check), self.assertRaises(ContentError):
                checks.task(check) if 'kill' in check else checks.condition(check)


if __name__ == '__main__':
    unittest.main()
