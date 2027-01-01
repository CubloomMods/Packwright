import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.magic_schools import pictures, school_files, taught
from packwright.integrations.mushoku_tensei.native_rules import NATIVE_RANKS

SPELLS = [
    {'id': 'mushoku_tensei:water_ball', 'school': 'water', 'rank': 'elementary', 'mana': 5},
    {'id': 'mushoku_tensei:formula_a_1', 'school': 'water', 'rank': 'elementary', 'mana': 5},
]
CONTENT = {
    'schools': [{'id': 'water', 'name': 'Water', 'color': '#000000'}],
    'studyPrices': {rank.name: 1 for rank in NATIVE_RANKS},
    'removed': ['sea'],
    'notTaught': '^mushoku_tensei:formula_',
    'originLabel': 'Can use magic',
}
TOMES = {rank.name: 10 for rank in NATIVE_RANKS}


class MagicSchoolsTests(unittest.TestCase):
    """Class MagicSchools behaves correctly"""

    def test_spells_the_content_excludes_are_not_taught(self) -> None:
        self.assertEqual([spell['id'] for spell in taught(CONTENT, SPELLS)], ['mushoku_tensei:water_ball'])
        self.assertEqual(len(pictures(CONTENT, SPELLS)), 2)

    def test_each_school_is_written_and_dropped_ones_removed(self) -> None:
        files = school_files(CONTENT, TOMES, SPELLS, {})
        self.assertEqual(sorted(files), ['sea.json', 'water.json'])
        self.assertEqual(files['sea.json'], {'remove': True})

    def test_only_the_first_seal_asks_for_a_magic_origin(self) -> None:
        water = school_files(CONTENT, TOMES, SPELLS, {})['water.json']
        assert isinstance(water, dict)
        asking = [
            number
            for number, rank in enumerate(water['ranks'])
            if any(line.get('fact') == 'origin' for line in rank['seal'].get('requires', []))
        ]
        self.assertEqual(asking, [0])

    def test_a_rank_with_no_tome_price_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            school_files(CONTENT, {}, SPELLS, {})


if __name__ == '__main__':
    unittest.main()
