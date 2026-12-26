import unittest

from packwright.integrations.ftbquests import snbt
from packwright.integrations.ftbquests.ids import hid


class TextHelpersTests(unittest.TestCase):
    """Class TextHelpers behaves correctly"""

    def test_q_escapes_quotes_and_backslashes(self) -> None:
        self.assertEqual(snbt.q('a"b\\c'), '"a\\"b\\\\c"')

    def test_item_snbt_omits_count_of_one(self) -> None:
        self.assertEqual(snbt.item_snbt('minecraft:stone'), '{id: "minecraft:stone"}')
        self.assertEqual(snbt.item_snbt('minecraft:stone', 3), '{id: "minecraft:stone", count: 3}')

    def test_ids_are_deterministic_16_hex_with_top_bit_clear(self) -> None:
        self.assertEqual(hid('quest:a:b'), hid('quest:a:b'))
        for n in range(3000):
            value = hid('seed%d' % n)
            self.assertRegex(value, r'^[0-9A-F]{16}$')
            self.assertLess(int(value, 16), 2**63, 'FTB Quests cannot target ids with the top bit set from a command')
