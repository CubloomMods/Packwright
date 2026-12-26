import tempfile
import unittest
from pathlib import Path
from unittest import mock

from packwright.core.errors import ConfigError
from packwright.features.pack.pin_updater import PinUpdater

OLD, NEW = 'a' * 40, 'b' * 40
URL = 'https://example.test/Packwright'


def remote_at(commit: str, times: dict | None = None) -> mock.Mock:
    """A remote whose branch is at `commit`; `times` says when each commit was made."""
    when = times or {OLD: 1, NEW: 2}
    return mock.Mock(**{'head.return_value': commit, 'committed_at.side_effect': lambda url, c: when[c]})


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
        remote = remote_at(NEW)
        self.assertEqual(PinUpdater(remote).update(self.root), (URL, OLD, NEW))
        remote.head.assert_called_once_with(URL, 'main')
        expected = f'[dependency-groups]\r\nrun = ["packwright @ git+{URL}@{NEW}"]\r\n'
        self.assertEqual((self.root / 'pyproject.toml').read_bytes(), expected.encode())

    def test_update_with_a_named_branch_asks_for_that_branch(self) -> None:
        self.write('[tool.packwright]\r\nbranch = "next"\r\n')
        remote = remote_at(NEW)
        PinUpdater(remote).update(self.root)
        remote.head.assert_called_once_with(URL, 'next')

    def test_update_without_a_recorded_commit_raises(self) -> None:
        (self.root / 'pyproject.toml').write_text('[project]\n', encoding='utf-8')
        with self.assertRaises(ConfigError):
            PinUpdater(remote_at(NEW)).update(self.root)

    def test_update_to_an_older_commit_raises_and_changes_nothing(self) -> None:
        self.write()
        before = (self.root / 'pyproject.toml').read_bytes()
        with self.assertRaisesRegex(ConfigError, 'older'):
            PinUpdater(remote_at(NEW, {OLD: 2, NEW: 1})).update(self.root)
        self.assertEqual((self.root / 'pyproject.toml').read_bytes(), before)

    def test_update_ignores_a_commented_out_dependency(self) -> None:
        other = f'# was "packwright @ git+https://old.test/fork@{"c" * 40}"\n'
        real = f'[dependency-groups]\nrun = ["packwright @ git+{URL}@{OLD}"]\n'
        (self.root / 'pyproject.toml').write_bytes((other + real).encode())
        remote = remote_at(NEW)
        PinUpdater(remote).update(self.root)
        remote.head.assert_called_once_with(URL, 'main')
        self.assertEqual((self.root / 'pyproject.toml').read_bytes(), (other + real.replace(OLD, NEW)).encode())

    def test_update_with_a_broken_pyproject_raises_a_config_error(self) -> None:
        (self.root / 'pyproject.toml').write_text(f'[broken\nrun = "packwright @ git+{URL}@{OLD}"\n', encoding='utf-8')
        with self.assertRaises(ConfigError):
            PinUpdater(remote_at(NEW)).update(self.root)
