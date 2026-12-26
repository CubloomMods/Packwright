import subprocess
import tempfile

from packwright.core.errors import ConfigError


class GitRemote:
    """Reads branch heads from a repository with the `git` command."""

    def head(self, url: str, branch: str) -> str:
        """The newest commit of `branch`, asked over the network; raises if there is no such branch."""
        output = self._git('ls-remote', '--', url, f'refs/heads/{branch}')
        if not output:
            raise ConfigError(f'{url} has no branch {branch!r}')
        return output.split()[0]

    def committed_at(self, url: str, commit: str) -> int:
        """When a commit was made. Downloads that one commit into a temporary folder; raises if it cannot."""
        with tempfile.TemporaryDirectory() as folder:
            self._git('init', '-q', '--bare', folder)
            self._git('-C', folder, 'fetch', '-q', '--depth=1', '--', url, commit)
            return int(self._git('-C', folder, 'show', '-s', '--format=%ct', 'FETCH_HEAD'))

    def _git(self, *args: str) -> str:
        """Runs Git and returns what it printed, raising ConfigError with its reason if it fails."""
        try:
            done = subprocess.run(['git', *args], check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as error:
            raise ConfigError(f'git {args[0]} failed: {error.stderr.strip()}') from error
        except OSError as error:
            raise ConfigError(f'cannot run git: {error}') from error
        return done.stdout.strip()
