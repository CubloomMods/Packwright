import os
import unittest

from packwright.core.errors import PackwrightError
from packwright.find_launcher import find_launcher

PATH = os.pathsep.join(['venv', 'system'])


def which(name: str, path: str) -> str | None:
    """Each folder has a python; none has a portablemc script."""
    return f'{path}/python' if name == 'python' else None


class FindLauncherTests(unittest.TestCase):
    """Method find_launcher behaves correctly"""

    def test_passes_over_a_python_without_the_module(self) -> None:
        found = find_launcher(PATH, which, lambda python: python.startswith('system'))
        self.assertEqual(found, ['system/python', '-m', 'portablemc'])

    def test_takes_the_script_when_there_is_one(self) -> None:
        self.assertEqual(find_launcher(PATH, lambda name, path: 'pmc', lambda python: False), ['pmc'])

    def test_says_when_nothing_has_it(self) -> None:
        with self.assertRaisesRegex(PackwrightError, 'portablemc'):
            find_launcher(PATH, which, lambda python: False)


if __name__ == '__main__':
    unittest.main()
