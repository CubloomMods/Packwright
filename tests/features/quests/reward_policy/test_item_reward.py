import unittest

from tests.features.quests.fake_chapter import M
from tests.features.quests.reward_policy.chapter import Chapter
from tests.features.quests.reward_policy.fixtures import check, quest


class ItemRewardTests(unittest.TestCase):
    """Class ItemReward behaves correctly"""

    def test_a_reward_that_alone_completes_a_later_item_task_is_an_error(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[M.Give('minecraft:iron_ingot', 8)])]),
            Chapter('b', [quest('need', tasks=[M.Item('minecraft:iron_ingot', 8)])]),
        )
        self.assertEqual([f.key for f in report.errors], ['completes-later: a/give -> b/need'])

    def test_a_partial_overlap_is_only_a_warning(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[M.Give('minecraft:iron_ingot', 8)])]),
            Chapter('b', [quest('need', tasks=[M.Item('minecraft:iron_ingot', 32)])]),
        )
        self.assertEqual(report.errors, ())
        self.assertEqual([f.kind for f in report.warnings], ['partial-overlap'])

    def test_a_crafted_only_task_cannot_be_completed_by_a_reward(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[M.Give('minecraft:iron_ingot', 8)])]),
            Chapter('b', [quest('need', tasks=[M.Item('minecraft:iron_ingot', 8, crafted=True)])]),
        )
        self.assertEqual((report.errors, report.warnings), ((), ()))

    def test_a_task_the_player_already_finished_is_harmless(self) -> None:
        chapter = Chapter(
            'a',
            [
                quest('need', tasks=[M.Item('minecraft:iron_ingot', 8)]),
                quest('give', deps=['need'], rewards=[M.Give('minecraft:iron_ingot', 8)]),
            ],
        )
        self.assertEqual(check(chapter).errors, ())

    def test_the_same_chapter_task_that_is_not_an_ancestor_still_counts(self) -> None:
        chapter = Chapter(
            'a',
            [
                quest('give', rewards=[M.Give('minecraft:iron_ingot', 8)]),
                quest('need', tasks=[M.Item('minecraft:iron_ingot', 8)]),
            ],
        )
        self.assertEqual(len(check(chapter).errors), 1)

    def test_an_unrelated_item_is_allowed(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[M.Give('minecraft:bread', 8)])]),
            Chapter('b', [quest('need', tasks=[M.Item('minecraft:iron_ingot', 8)])]),
        )
        self.assertEqual((report.errors, report.warnings), ((), ()))

    def test_a_valuable_item_reward_is_a_warning_with_its_value(self) -> None:
        report = check(Chapter('a', [quest('give', rewards=[M.Give('minecraft:emerald', 4)])]))
        self.assertEqual([f.kind for f in report.warnings], ['item-value'])
        self.assertIn('65,536', report.warnings[0].text)

    def test_the_same_reward_twice_in_a_chapter_is_a_warning(self) -> None:
        report = check(
            Chapter(
                'a',
                [
                    quest('one', rewards=[M.Give('minecraft:bread', 8)]),
                    quest('two', rewards=[M.Give('minecraft:bread', 8)]),
                ],
            )
        )
        self.assertEqual([f.kind for f in report.warnings], ['duplicate-reward'])
