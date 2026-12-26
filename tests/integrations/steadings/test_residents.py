import unittest

from packwright.integrations.steadings.residents import residents_file


class ResidentsTests(unittest.TestCase):
    """Class Residents behaves correctly"""

    def test_residents_file_puts_each_entity_in_its_slot(self) -> None:
        self.assertEqual(residents_file({'a': 'm:n'}), {'residents': {'a': {'entity': 'm:n'}}})
