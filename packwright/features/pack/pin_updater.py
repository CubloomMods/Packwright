import re
import tomllib
from pathlib import Path

from packwright.core.errors import ConfigError
from packwright.features.pack.ports import RemoteRepository

# The dependency line that installs Packwright from a commit: what stays, the repository, the commit.
PIN = re.compile(r'(packwright @ git\+(https://[^@"\s]+)@)([0-9a-f]{40})')


class PinUpdater:
    """Moves the Packwright commit a pack records to the head of the branch it follows."""

    def __init__(self, remote: RemoteRepository) -> None:
        """Ask `remote` where a branch is."""
        self.remote = remote

    def update(self, root: Path) -> tuple[str, str]:
        """Rewrites the commit in `root`/pyproject.toml and returns (old, new).

        The branch is `[tool.packwright] branch`, or `main`. Raises if no commit is recorded there.
        """
        path = root / 'pyproject.toml'
        if not path.is_file():
            raise ConfigError(f'no pyproject.toml in {root}')
        data = path.read_bytes()
        text = data.decode('utf-8')
        found = PIN.search(text)
        if not found:
            raise ConfigError(f'{path}: no "packwright @ git+https://...@<commit>" dependency')
        branch = tomllib.loads(text).get('tool', {}).get('packwright', {}).get('branch', 'main')
        commit = self.remote.head(found[2], branch)
        path.write_bytes(PIN.sub(lambda match: match[1] + commit, text).encode('utf-8'))
        return found[3], commit
