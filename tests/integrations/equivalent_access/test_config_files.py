import json
import tempfile
import unittest
from pathlib import Path

from packwright.integrations.equivalent_access import config_files


class ConfigFilesTests(unittest.TestCase):
    """Class ConfigFiles behaves correctly"""

    def test_stat_milestone_teaches_knowledge_only_when_given(self) -> None:
        self.assertNotIn('knowledge', config_files.stat_milestone('m', 'emc', 1, 'msg', 't', []))
        taught = config_files.stat_milestone('m', 'emc', 1, 'msg', 't', [], knowledge='k')
        self.assertEqual(taught['knowledge'], 'k')

    def test_fact_milestone_has_a_message_only_when_given(self) -> None:
        self.assertNotIn('message', config_files.fact_milestone('m', [], 't', []))
        self.assertEqual(config_files.fact_milestone('m', [], 't', [], 'hi')['message'], 'hi')

    def test_write_writes_each_named_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config_files.write(Path(tmp) / 'ea', {'income.json': config_files.income(1, 2)})
            written = json.loads((Path(tmp) / 'ea' / 'income.json').read_text(encoding='utf-8'))
        self.assertEqual(written, {'baseEmcPerMinute': 1, 'intervalTicks': 2})
