import unittest

from packwright.integrations.equivalent_access import shops


class RowsTests(unittest.TestCase):
    """Class Rows behaves correctly"""

    def test_library_entry_keeps_the_committed_key_order(self) -> None:
        row = shops.library_entry(
            entry_id='i', category='c', name='n', note='o', details=[], price=1, stack={}, commands=[], requires=[]
        )
        expected = ['id', 'category', 'name', 'note', 'details', 'price', 'limit', 'stack', 'commands', 'requires']
        self.assertEqual(list(row), expected)

    def test_locator_entry_can_be_bought_again_without_details(self) -> None:
        row = shops.locator_entry(entry_id='i', category='c', name='n', note='o', price=1, stack={})
        self.assertEqual((row['limit'], row['details']), (0, []))
