import unittest

from packwright.integrations.mushoku_tensei import commands


class CommandsTests(unittest.TestCase):
    """Class Commands behaves correctly"""

    def test_give_spell_names_the_spell(self) -> None:
        self.assertEqual(commands.give_spell('a:b'), 'mineshoku magic spell give a:b')

    def test_set_knowledge_names_the_school_and_value(self) -> None:
        self.assertEqual(commands.set_knowledge('fire', 40), 'mineshoku magic knowledge fire set 40')
