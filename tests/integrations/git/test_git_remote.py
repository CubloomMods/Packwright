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

    def commit(self, message: str) -> str:
        """Makes an empty commit and returns its id."""
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.test', 'commit', '-q', '--allow-empty', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def test_contains_of_an_earlier_commit_is_true(self) -> None:
        first = self.git('rev-parse', 'HEAD')
        self.assertTrue(GitRemote().contains(self.root, self.commit('two'), first))

    def test_contains_of_a_commit_from_another_branch_is_false(self) -> None:
        self.git('checkout', '-q', '-b', 'side')
        side = self.commit('side')
        self.git('checkout', '-q', 'main')
        self.assertFalse(GitRemote().contains(self.root, self.commit('newer'), side))

    def test_contains_of_an_unknown_commit_is_false(self) -> None:
        self.assertFalse(GitRemote().contains(self.root, self.git('rev-parse', 'HEAD'), 'a' * 40))

    def test_contains_of_an_unreachable_repository_raises(self) -> None:
        with self.assertRaises(ConfigError):
            GitRemote().contains(self.root + '/nowhere', 'a' * 40, 'b' * 40)

    def test_contains_of_a_commit_the_branch_was_rewound_past_is_false(self) -> None:
        first = self.git('rev-parse', 'HEAD')
        later = self.commit('later')
        self.git('reset', '-q', '--hard', first)
        self.assertFalse(GitRemote().contains(self.root, first, later))

    def test_contains_of_an_unreachable_repository_names_the_command_that_failed(self) -> None:
        with self.assertRaisesRegex(ConfigError, '^git fetch failed'):
            GitRemote().contains(self.root + '/nowhere', 'a' * 40, 'b' * 40)
