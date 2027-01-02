import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.item_values import item_values

VALUES = {
    'items': {'m:stone': 5, 'm:treatise': 100},
    'tomes': {'item': 'm:tome', 'component': 'm:spell', 'learns': 'm:book', 'byRank': {'elementary': 10}},
    'sellingTeaches': {'m:treatise': 'm:book'},
}
GEAR = {'component': 'm:gear', 'materialPrices': {}, 'qualityTimes': {}, 'parts': {}}


class ItemValuesTests(unittest.TestCase):
    """Class ItemValues behaves correctly"""

    def test_tomes_are_priced_by_rank_and_teach_a_book(self) -> None:
        entries = item_values(VALUES, GEAR, [{'id': 'm:a', 'rank': 'elementary'}])['values']
        assert isinstance(entries, dict)
        self.assertEqual(entries['m:tome'], {'by': 'm:spell', 'prices': {'10': ['m:a']}, 'learns': 'm:book'})
        self.assertEqual(entries['m:treatise'], {'value': 100, 'learns': 'm:book'})
        self.assertEqual(entries['m:stone'], 5)

    def test_a_rank_with_no_price_is_refused(self) -> None:
        with self.assertRaisesRegex(ContentError, 'mythic'):
            item_values(VALUES, GEAR, [{'id': 'm:a', 'rank': 'mythic'}])

    def test_a_missing_part_of_the_content_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            item_values({'items': {}}, GEAR, [])


if __name__ == '__main__':
    unittest.main()
