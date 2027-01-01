"""Tests for an Equivalent Access skill school file."""

import unittest

from packwright.integrations.equivalent_access.school_file import school_file


def rank(name: str, *skills: str) -> dict[str, object]:
    """A rank holding skills of these ids."""
    return {'id': name, 'skills': [{'id': skill} for skill in skills]}


class SchoolFileTests(unittest.TestCase):
    """Class SchoolFile behaves correctly"""

    def test_the_school_is_written_with_its_ranks(self) -> None:
        """Every argument lands under its key."""
        written = school_file('Water', 'a:bucket', '#000000', 1, {'f': 'path'}, [rank('one', 'x')])
        self.assertEqual((written['name'], written['order'], written['facts']), ('Water', 1, {'f': 'path'}))
        self.assertEqual(written['ranks'], [rank('one', 'x')])

    def test_the_limits_themselves_are_accepted(self) -> None:
        """Seven ranks and thirteen skills fit."""
        full = [rank('r0', *('s%d' % i for i in range(13)))] + [rank('r%d' % i) for i in range(1, 7)]
        self.assertEqual(len(school_file('Water', 'a:bucket', '#000000', 1, {}, full)['ranks']), 7)  # type: ignore[arg-type]

    def test_what_the_mod_would_leave_out_is_refused(self) -> None:
        """Too many ranks or skills and repeated ids raise."""
        for ranks in (
            [rank('r%d' % i) for i in range(8)],
            [rank('one', *('s%d' % i for i in range(14)))],
            [rank('one'), rank('one')],
            [rank('one', 'x'), rank('two', 'x')],
        ):
            with self.subTest(ranks=ranks), self.assertRaises(ValueError):
                school_file('Water', 'a:bucket', '#000000', 1, {}, ranks)


if __name__ == '__main__':
    unittest.main()
