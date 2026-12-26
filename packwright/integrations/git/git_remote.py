import subprocess

from packwright.core.errors import ConfigError


class GitRemote:
    """Reads branch heads from a repository with the `git` command."""

    def head(self, url: str, branch: str) -> str:
        """The newest commit of `branch`, asked over the network; raises if there is no such branch."""
        command = ['git', 'ls-remote', '--', url, f'refs/heads/{branch}']
        try:
            done = subprocess.run(command, check=True, capture_output=True, text=True)
        except (OSError, subprocess.CalledProcessError) as error:
            raise ConfigError(f'cannot read {url}: {error}') from error
        if not done.stdout.strip():
            raise ConfigError(f'{url} has no branch {branch!r}')
        return done.stdout.split()[0]
