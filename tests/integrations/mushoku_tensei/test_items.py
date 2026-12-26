import unittest

from packwright.integrations.mushoku_tensei import items


class ItemsTests(unittest.TestCase):
    """Class Items behaves correctly"""

    def test_spell_tome_holds_its_spell(self) -> None:
        self.assertEqual(items.spell_tome('a:b')['components'], {'mushoku_tensei:spell': 'a:b'})

    def test_treatise_holds_its_school_and_tier(self) -> None:
        expected = {'mushoku_tensei:school': 'fire', 'mushoku_tensei:tier': 2}
        self.assertEqual(items.treatise('fire', 2)['components'], expected)
