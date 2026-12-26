import json
import tempfile
import unittest
from pathlib import Path

from packwright.integrations.equivalent_access import shops


def empty_shop(facts: dict | None = None) -> object:
    return shops.shop(shop_id='s', title='T', icon='i', order=1, categories=[], entries=[], facts=facts)


class ShopsTests(unittest.TestCase):
    """Class Shops behaves correctly"""

    def test_shop_has_facts_only_when_given(self) -> None:
        self.assertNotIn('facts', empty_shop())
        self.assertEqual(list(empty_shop({'a': 'b'}))[4], 'facts')

    def test_write_shop_names_the_file_after_the_shop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            shops.write_shop(Path(tmp), empty_shop())
            written = json.loads((Path(tmp) / 'shops' / 's.json').read_text(encoding='utf-8'))
        self.assertEqual(written, empty_shop())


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
