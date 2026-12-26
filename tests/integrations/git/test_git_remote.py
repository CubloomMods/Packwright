import subprocess
import tempfile
import unittest

from packwright.core.errors import ConfigError
from packwright.integrations.git import GitRemote


class GitRemoteTests(unittest.TestCase):
    """Class GitRemote behaves correctly"""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.git('init', '-q', '-b', 'main')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.test', 'commit', '-q', '--allow-empty', '-m', 'one')

    def git(self, *args: str) -> str:
        """Runs Git in the temporary repository."""
        done = subprocess.run(['git', '-C', self.root, *args], check=True, capture_output=True, text=True)
        return done.stdout.strip()

    def test_head_of_an_existing_branch_is_its_commit(self) -> None:
        self.assertEqual(GitRemote().head(self.root, 'main'), self.git('rev-parse', 'HEAD'))

    def test_head_of_a_missing_branch_raises(self) -> None:
        with self.assertRaises(ConfigError):
            GitRemote().head(self.root, 'nothing')

    def test_committed_at_of_an_older_commit_is_its_time(self) -> None:
        first = self.git('rev-parse', 'HEAD')
        expected = int(self.git('show', '-s', '--format=%ct', first))
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.test', 'commit', '-q', '--allow-empty', '-m', 'two')
        self.assertEqual(GitRemote().committed_at(self.root, first), expected)
