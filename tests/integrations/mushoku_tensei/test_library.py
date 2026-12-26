import unittest
from types import SimpleNamespace

from packwright.integrations.mushoku_tensei.ladder import build_ranks
from packwright.integrations.mushoku_tensei.library_builder import LibraryBuilder

RANKS = build_ranks(
    (SimpleNamespace(name='low', proficiency=0, knowledge=10),),
    (SimpleNamespace(name='low', per_knowledge=2, spell_price=100),),
)
SPELL = {'id': 'mushoku_tensei:x_ball', 'school': 's', 'rank': 'low', 'mana': 1}


class LibraryTests(unittest.TestCase):
    """Class Library behaves correctly"""

    def test_build_puts_the_study_row_before_the_spells_of_its_rank(self) -> None:
        shop = LibraryBuilder([SPELL], {}, RANKS, [('s', 'S', 'minecraft:stone')]).build()
        self.assertEqual([e['id'] for e in shop['entries']], ['study_s_low', 'x_ball'])
        self.assertEqual(shop['entries'][1]['name'], 'X Ball')
