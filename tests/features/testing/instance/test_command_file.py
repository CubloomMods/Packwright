import unittest

from packwright.features.testing.instance import (
    parse_commands,
)


class CommandFileTests(unittest.TestCase):
    """Class CommandFile behaves correctly"""

    def test_parse_skips_blanks_and_comments(self) -> None:
        self.assertEqual(
            parse_commands('# boot\n\n45 projecte reloadEMC\n 2.5   say hi there \n'),
            [(45.0, 'projecte reloadEMC'), (2.5, 'say hi there')],
        )

    def test_bad_lines_are_reported_with_their_number(self) -> None:
        with self.assertRaisesRegex(ValueError, 'line 2'):
            parse_commands('1 ok\nreload\n')
        with self.assertRaisesRegex(ValueError, 'line 1'):
            parse_commands('5\n')
