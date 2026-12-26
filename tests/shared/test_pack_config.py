import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import ConfigError
from packwright.shared.pack_config import PackConfig


class PackConfigTests(unittest.TestCase):
    """Class PackConfig behaves correctly"""

    def load(self, text: str) -> object:
        """Loads a config from this text, or from no file when the text is None."""
        with tempfile.TemporaryDirectory() as tmp:
            if text is not None:
                Path(tmp, 'packwright.json').write_text(text, encoding='utf-8')
            return PackConfig.load(tmp)

    def test_load_reads_camel_case_keys(self) -> None:
        config = self.load('{"name": "n", "slug": "s", "version": "1", "loaderVersion": "9"}')
        self.assertEqual((config.loader_version, config.loader_label), ('9', 'NeoForge'))

    def test_load_refuses_a_missing_file_unknown_key_or_missing_key(self) -> None:
        for text in (None, '{"name": "n", "slug": "s", "version": "1", "nope": 1}', '{"name": "n"}'):
            with self.assertRaises(ConfigError, msg=text):
                self.load(text)
