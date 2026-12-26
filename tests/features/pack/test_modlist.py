import unittest

from packwright.features.pack import modlist


class ModListTests(unittest.TestCase):
    """Class ModList behaves correctly"""

    def test_parses_comments_pins_and_rejects_duplicates(self) -> None:
        entries = modlist.parse('# c\n\nalpha core\nbeta qol 77\n')
        self.assertEqual([(e.slug, e.category, e.pin) for e in entries], [('alpha', 'core', None), ('beta', 'qol', 77)])
        with self.assertRaises(ValueError):
            modlist.parse('alpha core\nalpha qol\n')
        with self.assertRaises(ValueError):
            modlist.parse('alpha\n')
