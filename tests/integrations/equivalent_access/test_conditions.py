import unittest

from packwright.integrations.equivalent_access import conditions


class ConditionsTests(unittest.TestCase):
    """Class Conditions behaves correctly"""

    def test_at_least_leaves_out_missing_words(self) -> None:
        self.assertEqual(conditions.at_least('a', 1), {'fact': 'a', 'min': 1})

    def test_below_keeps_the_label_and_short(self) -> None:
        made = conditions.below('a', 2, label='L', short='S')
        self.assertEqual(made, {'fact': 'a', 'below': 2, 'label': 'L', 'short': 'S'})

    def test_fact_ids_reads_every_kind_of_condition(self) -> None:
        made = [conditions.at_least('a', 1), conditions.knows('b', ['x']), conditions.lacks('c', 'x', 'L')]
        self.assertEqual(conditions.fact_ids(made), {'a', 'b', 'c'})
