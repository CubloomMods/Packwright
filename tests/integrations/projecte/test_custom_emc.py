import json
import tempfile
import unittest
from pathlib import Path

from packwright.integrations.projecte.custom_emc import write_custom_emc


class CustomEmcTests(unittest.TestCase):
    """Class CustomEmc behaves correctly"""

    def test_write_custom_emc_sorts_entries_by_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'custom_emc.json'
            write_custom_emc(path, {'b:x': 2, 'a:y': 1}, 'note')
            written = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(written['comment'], 'note')
        self.assertEqual([e['id'] for e in written['entries']], ['a:y', 'b:x'])
