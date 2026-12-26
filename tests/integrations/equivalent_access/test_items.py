import unittest

from packwright.integrations.equivalent_access import items


class ItemsTests(unittest.TestCase):
    """Class Items behaves correctly"""

    def test_voucher_tier_changes_at_each_limit(self) -> None:
        tiers = [items.voucher_tier(n) for n in (999, 1_000, 10_000, 100_000, 1_000_000)]
        self.assertEqual(tiers, ['bronze', 'silver', 'gold', 'platinum', 'diamond'])

    def test_shop_stack_holds_one_item_with_its_component(self) -> None:
        stack = items.shop_stack(items.summon_sigil('a:b'))
        self.assertEqual(stack['components'], {'equivalent_access:summon': 'a:b'})
        self.assertEqual((stack['id'], stack['count']), ('equivalent_access:summon_sigil', 1))
