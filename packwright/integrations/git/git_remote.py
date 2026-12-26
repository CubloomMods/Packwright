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

    def contains(self, url: str, commit: str, earlier: str) -> bool:
        """Whether `commit` was built on `earlier`. Downloads its history, without files, into a temporary folder.

        Raises if the history cannot be downloaded.
        """
        with tempfile.TemporaryDirectory() as folder:
            self._git('init', '-q', '--bare', folder)
            self._git('-C', folder, 'fetch', '-q', '--filter=tree:0', '--', url, commit)
            question = ['git', '-C', folder, 'merge-base', '--is-ancestor', earlier, commit]
            return subprocess.run(question, check=False, capture_output=True).returncode == 0

    def _git(self, *args: str) -> str:
        """Runs Git and returns what it printed, raising ConfigError with its reason if it fails."""
        try:
            done = subprocess.run(['git', *args], check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as error:
            command = args[2] if args[0] == '-C' else args[0]
            raise ConfigError(f'git {command} failed: {error.stderr.strip()}') from error
        except OSError as error:
            raise ConfigError(f'cannot run git: {error}') from error
        return done.stdout.strip()
