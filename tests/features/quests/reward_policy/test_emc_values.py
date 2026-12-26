import json
import tempfile
import unittest
from pathlib import Path

from packwright.shared.emc_values import EmcValues


class EmcValuesTests(unittest.TestCase):
    """Class EmcValues behaves correctly"""

    def test_custom_values_override_the_baseline_and_missing_items_are_worth_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base, custom = Path(tmp) / 'base.json', Path(tmp) / 'custom.json'
            base.write_text(json.dumps([{'item': 'a:x', 'emc': 5}, {'item': 'a:y', 'emc': 7}]), encoding='utf-8')
            custom.write_text(json.dumps({'entries': [{'id': 'a:y', 'emc': 100}]}), encoding='utf-8')
            values = EmcValues.load(base, custom)
            self.assertEqual((values.of('a:x'), values.of('a:y'), values.of('a:none')), (5, 100, 0))
