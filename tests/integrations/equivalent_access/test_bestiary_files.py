"""Tests for the Equivalent Access Bestiary files."""

import unittest
from dataclasses import replace

from packwright.integrations.equivalent_access.bestiary_creature import BestiaryCreature
from packwright.integrations.equivalent_access.bestiary_files import bestiary_files
from packwright.integrations.equivalent_access.kill_milestone import KillMilestone

HUNTER = KillMilestone('Hunter', 25, 5000)
WOLF = BestiaryCreature('a:wolf')


class BestiaryFilesTests(unittest.TestCase):
    """Class BestiaryFiles behaves correctly"""

    def test_only_the_listed_creatures_keep_a_sigil(self) -> None:
        """The mod loses its sigils and each creature's file gives one back."""
        files = bestiary_files('a', [WOLF])
        self.assertEqual(files[''], {'settings.json': {'mods': {'a': {'sigil': False}}}})
        self.assertEqual(files['creatures/a'], {'wolf.json': {'sigil': True}})

    def test_a_boss_with_milestones_says_so(self) -> None:
        """Boss status and milestones are written into the file."""
        dragon = BestiaryCreature('a:dragon', (HUNTER,), boss=True)
        content = bestiary_files('a', [dragon])['creatures/a']['dragon.json']
        self.assertEqual(
            content, {'sigil': True, 'boss': True, 'milestones': [{'name': 'Hunter', 'kills': 25, 'coins': 5000}]}
        )

    def test_what_the_mod_would_refuse_is_refused(self) -> None:
        """Foreign ids, repeats and empty milestones all raise."""
        for creatures in (
            [BestiaryCreature('b:wolf')],
            [BestiaryCreature('a:')],
            [WOLF, WOLF],
            [replace(WOLF, milestones=(HUNTER, HUNTER))],
            [replace(WOLF, milestones=(replace(HUNTER, kills=0),))],
            [replace(WOLF, milestones=(replace(HUNTER, coins=0),))],
        ):
            with self.assertRaises(ValueError):
                bestiary_files('a', creatures)


if __name__ == '__main__':
    unittest.main()
