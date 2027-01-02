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

    def test_a_spell_carries_the_keys_of_the_text_the_mod_has(self) -> None:
        names = {'spell.mushoku_tensei.water_ball.desc': 'Fires water.'}
        water = school_files(CONTENT, TOMES, SPELLS, names)['water.json']
        assert isinstance(water, dict)
        skill = water['ranks'][0]['skills'][0]
        self.assertEqual(skill['description'], 'spell.mushoku_tensei.water_ball.desc')
        self.assertNotIn('chant', skill)

    def test_a_gate_line_of_the_content_goes_on_its_seal(self) -> None:
        school = CONTENT['schools'][0] | {'gates': {'elementary': 'First drops.'}}
        water = school_files(CONTENT | {'schools': [school]}, TOMES, SPELLS, {})['water.json']
        assert isinstance(water, dict)
        self.assertEqual(water['ranks'][0]['seal']['description'], 'First drops.')

    def test_a_spell_carries_its_effect_lines_and_its_mana_badge(self) -> None:
        effects = {'water_ball': [['minecraft:water_bucket', 'A ball of water.']]}
        water = school_files(CONTENT, TOMES, SPELLS, {}, effects)['water.json']
        assert isinstance(water, dict)
        skill = water['ranks'][0]['skills'][0]
        self.assertEqual(skill['effects'], [{'icon': 'minecraft:water_bucket', 'text': 'A ball of water.'}])
        self.assertEqual((skill['note'], skill['noteIcon']), ('5 mana', 'minecraft:lapis_lazuli'))

    def test_effects_of_a_spell_that_is_not_taught_are_refused(self) -> None:
        with self.assertRaises(ContentError):
            school_files(CONTENT, TOMES, SPELLS, {}, {'fire_ball': [['minecraft:stick', 'x']]})

    def test_a_taught_spell_with_no_effect_lines_is_written_without_them(self) -> None:
        water = school_files(CONTENT, TOMES, SPELLS, {}, {'water_ball': []})['water.json']
        assert isinstance(water, dict)
        self.assertNotIn('effects', water['ranks'][0]['skills'][0])

    def test_school_lines_carry_their_schools_picture_instead_of_its_name(self) -> None:
        spells = [SPELLS[0] | {'rank': 'intermediate', 'secondary': 'fire'}]
        content = CONTENT | {'schools': [*CONTENT['schools'], {'id': 'fire', 'name': 'Fire', 'color': '#000000'}]}
        files = school_files(content, TOMES, spells, {})
        water, fire = files['water.json'], files['fire.json']
        assert isinstance(water, dict)
        assert isinstance(fire, dict)
        rank = next(rank for rank in water['ranks'] if rank['id'] == 'intermediate')
        lines = {line['fact']: line for line in rank['skills'][0]['requires']}
        self.assertEqual(lines['water_proficiency']['label'], 'Proficiency')
        self.assertEqual(lines['water_proficiency']['icon'], water['icon'])
        self.assertEqual(lines['fire_proficiency']['label'], 'Proficiency')
        self.assertEqual(lines['fire_proficiency']['icon'], fire['icon'])
        self.assertEqual(lines['fire_knowledge']['label'], 'Knowledge')
        self.assertIn('Knowledge', [line['label'] for line in rank['seal']['requires']])

    def test_a_rank_with_no_tome_price_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            school_files(CONTENT, {}, SPELLS, {})


if __name__ == '__main__':
    unittest.main()
