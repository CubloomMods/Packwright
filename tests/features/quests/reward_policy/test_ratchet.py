import tempfile
import unittest
from pathlib import Path

from packwright.features.quests.reward_policy import read_ratchet
from tests.features.quests.fake_chapter import M
from tests.features.quests.reward_policy.chapter import Chapter
from tests.features.quests.reward_policy.fixtures import check, quest


class RatchetTests(unittest.TestCase):
    """Class Ratchet behaves correctly"""

    def report(self) -> object:
        """A report with exactly one error: a reward that completes a later quest."""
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
