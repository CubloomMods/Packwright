"""Tests for the Equivalent Access value file."""

import unittest

from packwright.integrations.equivalent_access.values_file import values_file
from packwright.integrations.equivalent_access.variant_prices import VariantPrices


class ValuesFileTests(unittest.TestCase):
    """Class ValuesFile behaves correctly"""

    def test_plain_values_are_written_as_numbers(self) -> None:
        """A plain value is the number itself."""
        self.assertEqual(values_file({'a:gem': 5}), {'values': {'a:gem': 5}})

    def test_variants_are_grouped_by_price_and_teach_the_given_item(self) -> None:
        """Names that share a price share one line, and each item keeps its own entry."""
        tome = VariantPrices('a:tome', 'a:spell', {'a:water': 10, 'a:fire': 10, 'a:storm': 30}, 'minecraft:book')
        orb = VariantPrices('a:orb', 'a:kind', {'a:red': 1}, 'minecraft:book')
        prices = {'10': ['a:fire', 'a:water'], '30': ['a:storm']}
        written = values_file({}, (tome, orb))
        self.assertEqual(
            written['values'],
            {
                'a:tome': {'by': 'a:spell', 'prices': prices, 'learns': 'minecraft:book'},
                'a:orb': {'by': 'a:kind', 'prices': {'1': ['a:red']}, 'learns': 'minecraft:book'},
            },
        )

    def test_an_item_cannot_be_priced_twice(self) -> None:
        """A plain value and variants, or two sets of variants, would overwrite each other."""
        tome = VariantPrices('a:tome', 'a:spell', {'a:fire': 1}, 'minecraft:book')
        with self.assertRaises(ValueError):
            values_file({'a:tome': 1}, (tome,))
        with self.assertRaises(ValueError):
            values_file({}, (tome, tome))

    def test_prices_must_be_whole_numbers_above_zero(self) -> None:
        """Zero, negative and fractional prices are refused, plain or by variant."""
        for price in (0, -1, 2.5):
            with self.subTest(price=price):
                with self.assertRaises(ValueError):
                    values_file({'a:gem': price})  # type: ignore[dict-item]
                with self.assertRaises(ValueError):
                    values_file({}, (VariantPrices('a:tome', 'a:spell', {'a:fire': price}, 'a:book'),))  # type: ignore[dict-item]

    def test_variants_need_prices_and_something_to_teach(self) -> None:
        """An empty price list or nothing to teach is a mistake."""
        with self.assertRaises(ValueError):
            values_file({}, (VariantPrices('a:tome', 'a:spell', {}, 'a:book'),))
        with self.assertRaises(ValueError):
            values_file({}, (VariantPrices('a:tome', 'a:spell', {'a:fire': 1}, ''),))


if __name__ == '__main__':
    unittest.main()
