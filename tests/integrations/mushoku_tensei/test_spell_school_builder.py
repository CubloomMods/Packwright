"""Tests for the skill schools of Mineshoku's magic."""

import unittest

from packwright.integrations.mushoku_tensei.rank import Rank
from packwright.integrations.mushoku_tensei.spell_school_builder import SpellSchoolBuilder

RANKS = (Rank('elementary', 0, 10, 0, 5, 100), Rank('intermediate', 25, 40, 10, 5, 200))
SPELLS = [
    {'id': 'a:splash', 'school': 'water', 'rank': 'elementary', 'mana': 10},
    {'id': 'a:steam', 'school': 'water', 'secondary': 'fire', 'rank': 'intermediate', 'mana': 22},
    {'id': 'a:spark', 'school': 'fire', 'rank': 'elementary', 'mana': 10},
]


def water() -> dict:
    """The Water school built from the spells above."""
    builder = SpellSchoolBuilder(SPELLS, {'spell.a.splash': 'Splash!'}, RANKS, {'water': 'Water', 'fire': 'Fire'})
    return builder.school('water', 'a:bucket', '#000000', 1)


class SpellSchoolBuilderTests(unittest.TestCase):
    """Class SpellSchoolBuilder behaves correctly"""

    def test_a_school_holds_its_own_spells_under_their_ranks(self) -> None:
        """Another school's spells stay out, and a spell without a name gets one from its id."""
        ranks = water()['ranks']
        self.assertEqual([[s['name'] for s in r['skills']] for r in ranks], [['Splash!'], ['Steam']])

    def test_a_rank_opens_by_its_knowledge_after_the_rank_below(self) -> None:
        """The first seal asks only the origin; the next asks practice and the Knowledge before it."""
        first, second = (r['seal'] for r in water()['ranks'])
        self.assertEqual(len(first['requires']), 1)
        self.assertEqual([c.get('min') for c in second['requires'][1:]], [25, 10])
        self.assertEqual(second['verify'][0]['min'], 40)
        self.assertEqual(second['commands'], ['mineshoku magic knowledge water set 40'])

    def test_a_melded_spell_asks_for_its_second_school(self) -> None:
        """Practice in both schools and the second school's Knowledge."""
        skill = water()['ranks'][1]['skills'][0]
        self.assertEqual([c.get('min') for c in skill['requires'][1:]], [25, 25, 40])
        self.assertIn('fire', ' '.join(water()['facts'].values()))

    def test_a_spell_is_taught_and_owned_while_known(self) -> None:
        """Buying teaches the spell to the buyer."""
        skill = water()['ranks'][0]['skills'][0]
        self.assertEqual(skill['commands'], ['execute as %player% run mineshoku magic spell give a:splash'])
        self.assertEqual(skill['verify'][0]['of'], ['a:splash'])
        self.assertEqual((skill['price'], skill['note']), (100, '10 mana'))

    def test_more_ranks_than_the_mod_draws_are_refused(self) -> None:
        """An eighth rank is named in the error instead of running out of colours."""
        ranks = tuple(Rank(f'rank{number}', 0, 10, 0, 5, 100) for number in range(8))
        with self.assertRaisesRegex(ValueError, '8 ranks'):
            SpellSchoolBuilder([], {}, ranks, {'water': 'Water'}).school('water', 'a:b', '#000000', 1)

    def test_a_spell_of_an_unknown_rank_is_refused(self) -> None:
        """It would otherwise be left out without a word."""
        spells = [{'id': 'a:wave', 'school': 'water', 'rank': 'mythic', 'mana': 1}]
        with self.assertRaisesRegex(ValueError, 'mythic'):
            SpellSchoolBuilder(spells, {}, RANKS, {'water': 'Water'}).school('water', 'a:bucket', '#000000', 1)


if __name__ == '__main__':
    unittest.main()
