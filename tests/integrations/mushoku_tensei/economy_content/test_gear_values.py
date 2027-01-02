import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.gear_values import gear_values, part_rules

GEAR = {
    'component': 'm:gear',
    'materialPrices': {'copper': 75},
    'qualityTimes': {'1': 1},
    'parts': {'war_hammer': [5, 1]},
}


class GearValuesTests(unittest.TestCase):
    """Class GearValues behaves correctly"""

    def test_part_rules_prices_each_part_by_its_units(self) -> None:
        self.assertEqual(
            part_rules('m:gear', {'copper': 75, 'iron': 200}, [3, 1]),
            [
                {'each': 'm:gear', 'field': 'materials.0', 'prices': {'copper': 225, 'iron': 600}},
                {'each': 'm:gear', 'field': 'materials.1', 'prices': {'copper': 75, 'iron': 200}},
            ],
        )

    def test_part_rules_without_parts_is_empty(self) -> None:
        self.assertEqual(part_rules('m:gear', {'copper': 75}, []), [])

    def test_forged_gear_cannot_be_bought(self) -> None:
        entry = gear_values(GEAR)['mushoku_tensei:forged_war_hammer']
        assert isinstance(entry, dict)
        self.assertFalse(entry['learns'])
        self.assertNotIn('value', entry)

    def test_gear_values_multiplies_the_parts_by_quality_last(self) -> None:
        entry = gear_values(GEAR)['mushoku_tensei:forged_war_hammer']
        assert isinstance(entry, dict)
        self.assertEqual(
            entry['rules'],
            [
                {'each': 'm:gear', 'field': 'materials.0', 'prices': {'copper': 375}},
                {'each': 'm:gear', 'field': 'materials.1', 'prices': {'copper': 75}},
                {'by': 'm:gear', 'field': 'quality', 'times': {'1': 1}},
            ],
        )

    def test_a_missing_part_of_the_content_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            gear_values({'parts': {'dagger': [1, 1]}})


if __name__ == '__main__':
    unittest.main()
