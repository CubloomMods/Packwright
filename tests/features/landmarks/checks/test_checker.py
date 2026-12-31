import unittest
from unittest.mock import Mock

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.checks.checker import Checker


class CheckerTests(unittest.TestCase):
    """Class Checker behaves correctly"""

    def test_run_gathers_every_check_of_every_place(self) -> None:
        places = Mock(**{'ids.return_value': ['inn', 'mill']})
        first = Mock(**{'problems.return_value': ['a']})
        second = Mock(**{'problems.return_value': []})
        self.assertEqual(Checker(places, Mock(), [first, second]).run(), {'inn': ['a'], 'mill': ['a']})
        self.assertEqual(second.problems.call_count, 2)

    def test_run_reports_a_broken_place_and_checks_the_rest(self) -> None:
        places = Mock(**{'ids.return_value': ['bad', 'inn'], 'load.side_effect': [InvalidDataError('no file'), Mock()]})
        self.assertEqual(Checker(places, Mock(), []).run(), {'bad': ['no file'], 'inn': []})


if __name__ == '__main__':
    unittest.main()
