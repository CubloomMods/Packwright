import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.gear_values import gear_values, prices

GEAR = {
    'component': 'm:gear',
    'materialPrices': {'copper': 75},
    'qualityTimes': {'1': 1},
    'parts': {'dagger': [1, 1], 'war_hammer': [5, 1]},
}


class GearValuesTests(unittest.TestCase):
    """Class GearValues behaves correctly"""

    def test_a_small_item_sells_for_half(self) -> None:
        self.assertEqual(prices({'copper': 75}, [1, 1]), {'copper': 37})
        self.assertEqual(prices({'copper': 75}, [5, 1]), {'copper': 75})

    def test_forged_gear_cannot_be_bought(self) -> None:
        entry = gear_values(GEAR)['mushoku_tensei:forged_dagger']
        assert isinstance(entry, dict)
        self.assertFalse(entry['learns'])
        self.assertNotIn('value', entry)

    def test_a_missing_part_of_the_content_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            gear_values({'parts': {'dagger': [1, 1]}})


if __name__ == '__main__':
    unittest.main()
