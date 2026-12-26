import json
import tempfile
import unittest
from pathlib import Path

from packwright.features.quests.reward_policy import RewardPolicy, read_ratchet
from packwright.shared.emc_values import EmcValues
from tests.features.quests.fixtures import FakeChapter, M

EMC = EmcValues({'minecraft:iron_ingot': 256, 'minecraft:emerald': 16384, 'minecraft:bread': 72})


def quest(key: str, deps: tuple | list = (), tasks: list | None = None, rewards: tuple | list = ()) -> object:
    return M.Quest(
        key=key,
        title=key,
        icon='minecraft:stone',
        x=0,
        y=0,
        deps=list(deps),
        tasks=tasks or [M.Check()],
        rewards=list(rewards),
    )


def check(*chapters: object) -> object:
    return RewardPolicy(EMC, item_warn_emc=5_000).check(list(chapters))


class Chapter(FakeChapter):
    def __init__(self, key: str, quests: list) -> None:
        self.key, self._quests = key, quests

    def quests(self) -> object:
        return self._quests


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


class SigilTests(unittest.TestCase):
    """Class Sigil behaves correctly"""

    def test_a_sigil_for_a_later_required_kill_is_an_error(self) -> None:
        chapter = Chapter(
            'a',
            [quest('lair', rewards=[M.Sigil('m:dragon')]), quest('slay', deps=['lair'], tasks=[M.Kill('m:dragon')])],
        )
        self.assertEqual([f.key for f in check(chapter).errors], ['sigil-shortcut: a/lair -> a/slay'])

    def test_a_sigil_for_a_kill_in_another_chapter_is_an_error(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[M.Sigil('m:goblin')])]),
            Chapter('b', [quest('hunt', tasks=[M.Kill('m:goblin')])]),
        )
        self.assertEqual([f.kind for f in report.errors], ['sigil-shortcut'])

    def test_a_retry_sigil_for_the_kill_just_done_is_a_warning(self) -> None:
        chapter = Chapter('a', [quest('boar', tasks=[M.Kill('m:boar')], rewards=[M.Sigil('m:boar')])])
        report = check(chapter)
        self.assertEqual(report.errors, ())
        self.assertEqual([f.kind for f in report.warnings], ['sigil-retry'])

    def test_a_sigil_for_an_entity_no_quest_kills_is_allowed(self) -> None:
        self.assertEqual(check(Chapter('a', [quest('x', rewards=[M.Sigil('m:wolf')])])).warnings, ())


class RatchetTests(unittest.TestCase):
    """Class Ratchet behaves correctly"""

    def report(self) -> object:
        return check(
            Chapter('a', [quest('give', rewards=[M.Give('minecraft:iron_ingot', 8)])]),
            Chapter('b', [quest('need', tasks=[M.Item('minecraft:iron_ingot', 8)])]),
        )

    def test_a_listed_error_is_tolerated_and_an_unlisted_one_is_not(self) -> None:
        report = self.report()
        self.assertEqual(report.unexpected({'completes-later: a/give -> b/need'}), [])
        self.assertEqual(len(report.unexpected(set())), 1)

    def test_a_listed_error_that_no_longer_happens_is_stale(self) -> None:
        self.assertEqual(
            self.report().stale({'completes-later: a/give -> b/need', 'sigil-shortcut: x/y -> x/z'}),
            ['sigil-shortcut: x/y -> x/z'],
        )

    def test_the_ratchet_file_ignores_comments_and_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'r.txt'
            path.write_text('# comment\n\nkind: a -> b\n', encoding='utf-8')
            self.assertEqual(read_ratchet(path), {'kind: a -> b'})


class EmcValuesTests(unittest.TestCase):
    """Class EmcValues behaves correctly"""

    def test_custom_values_override_the_baseline_and_missing_items_are_worth_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base, custom = Path(tmp) / 'base.json', Path(tmp) / 'custom.json'
            base.write_text(json.dumps([{'item': 'a:x', 'emc': 5}, {'item': 'a:y', 'emc': 7}]), encoding='utf-8')
            custom.write_text(json.dumps({'entries': [{'id': 'a:y', 'emc': 100}]}), encoding='utf-8')
            values = EmcValues.load(base, custom)
            self.assertEqual((values.of('a:x'), values.of('a:y'), values.of('a:none')), (5, 100, 0))
