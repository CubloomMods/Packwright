import unittest

from packwright.integrations.equivalent_access.rewards import Sigil
from tests.features.quests.fake_chapter import M
from tests.features.quests.reward_policy.chapter import Chapter
from tests.features.quests.reward_policy.fixtures import check, quest


class SigilRuleTests(unittest.TestCase):
    """Class SigilRule behaves correctly"""

    def test_a_sigil_for_a_later_required_kill_is_an_error(self) -> None:
        chapter = Chapter(
            'a',
            [quest('lair', rewards=[Sigil('m:dragon')]), quest('slay', deps=['lair'], tasks=[M.Kill('m:dragon')])],
        )
        self.assertEqual([f.key for f in check(chapter).errors], ['sigil-shortcut: a/lair -> a/slay'])

    def test_a_sigil_for_a_kill_in_another_chapter_is_an_error(self) -> None:
        report = check(
            Chapter('a', [quest('give', rewards=[Sigil('m:goblin')])]),
            Chapter('b', [quest('hunt', tasks=[M.Kill('m:goblin')])]),
        )
        self.assertEqual([f.kind for f in report.errors], ['sigil-shortcut'])

    def test_a_retry_sigil_for_the_kill_just_done_is_a_warning(self) -> None:
        chapter = Chapter('a', [quest('boar', tasks=[M.Kill('m:boar')], rewards=[Sigil('m:boar')])])
        report = check(chapter)
        self.assertEqual(report.errors, ())
        self.assertEqual([f.kind for f in report.warnings], ['sigil-retry'])

    def test_a_sigil_for_an_entity_no_quest_kills_is_allowed(self) -> None:
        self.assertEqual(check(Chapter('a', [quest('x', rewards=[Sigil('m:wolf')])])).warnings, ())
