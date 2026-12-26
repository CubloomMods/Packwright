import re
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2] / 'packwright'
GENERIC = ('features', 'shared', 'core')
# Names of mods and of things only one mod has. A new integration adds its own words here.
MOD_WORDS = re.compile(
    r'mushoku|mineshoku|equivalent.?access|projecte\b|steadings|ftb ?quests|proficiency|knowledge|\bsigil|\bspell(s|_|\b)',
    re.I,
)


class LayersTests(unittest.TestCase):
    """Class Layers behaves correctly"""

    def lines(self) -> list:
        """Every line of the generic folders, with where it is."""
        return [
            (f'{path.relative_to(PACKAGE).as_posix()}:{number}', line)
            for folder in GENERIC
            for path in (PACKAGE / folder).rglob('*.py')
            for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1)
        ]

    def test_generic_code_never_imports_an_integration(self) -> None:
        self.assertEqual([where for where, line in self.lines() if 'packwright.integrations' in line], [])

    def test_generic_code_never_names_a_mod(self) -> None:
        self.assertEqual([f'{where}: {line.strip()}' for where, line in self.lines() if MOD_WORDS.search(line)], [])
