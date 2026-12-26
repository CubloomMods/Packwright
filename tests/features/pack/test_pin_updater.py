import tempfile
import unittest
from pathlib import Path
from unittest import mock

from packwright.core.errors import ConfigError
from packwright.features.pack.pin_updater import PinUpdater

OLD, NEW = 'a' * 40, 'b' * 40
URL = 'https://example.test/Packwright'


class PinUpdaterTests(unittest.TestCase):
    """Class PinUpdater behaves correctly"""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, extra: str = '') -> None:
        """A pack's pyproject that records the old commit."""
        text = f'[dependency-groups]\r\nrun = ["packwright @ git+{URL}@{OLD}"]\r\n{extra}'
        (self.root / 'pyproject.toml').write_bytes(text.encode())

    def test_update_moves_the_commit_to_main_and_keeps_the_rest_of_the_file(self) -> None:
        self.write()
        remote = mock.Mock(**{'head.return_value': NEW})
        self.assertEqual(PinUpdater(remote).update(self.root), (OLD, NEW))
        remote.head.assert_called_once_with(URL, 'main')
        expected = f'[dependency-groups]\r\nrun = ["packwright @ git+{URL}@{NEW}"]\r\n'
        self.assertEqual((self.root / 'pyproject.toml').read_bytes(), expected.encode())

    def test_update_with_a_named_branch_asks_for_that_branch(self) -> None:
        self.write('[tool.packwright]\r\nbranch = "next"\r\n')
        remote = mock.Mock(**{'head.return_value': NEW})
        PinUpdater(remote).update(self.root)
        remote.head.assert_called_once_with(URL, 'next')

    def test_update_without_a_recorded_commit_raises(self) -> None:
        (self.root / 'pyproject.toml').write_text('[project]\n', encoding='utf-8')
        with self.assertRaises(ConfigError):
            PinUpdater(mock.Mock()).update(self.root)
