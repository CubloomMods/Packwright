"""Tests for the Equivalent Access Bestiary files."""

import unittest

from packwright.integrations.equivalent_access.bestiary_files import bestiary_files


class BestiaryFilesTests(unittest.TestCase):
    """Class BestiaryFiles behaves correctly"""

    def test_only_the_listed_creatures_keep_a_sigil(self) -> None:
        """The mod loses its sigils and each creature's file gives one back."""
        files = bestiary_files('a', ['a:wolf'])
        self.assertEqual(files[''], {'settings.json': {'mods': {'a': {'sigil': False}}}})
        self.assertEqual(files['creatures/a'], {'wolf.json': {'sigil': True}})

    def test_mistakes_are_refused(self) -> None:
        """Another mod's creature, a bare name and a repeat all raise."""
        for creatures in (['b:wolf'], ['wolf'], ['a:wolf', 'a:wolf']):
            with self.subTest(creatures=creatures), self.assertRaises(ValueError):
                bestiary_files('a', creatures)


if __name__ == '__main__':
    unittest.main()
