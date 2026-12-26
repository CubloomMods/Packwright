import json
import tempfile
import unittest
from pathlib import Path

from packwright.integrations.equivalent_access import shops
from tests.integrations.equivalent_access.shops.fixtures import empty_shop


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
