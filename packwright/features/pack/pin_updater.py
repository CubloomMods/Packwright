import re
import tomllib
from pathlib import Path

from packwright.core.errors import ConfigError
from packwright.features.pack.ports import RemoteRepository

# A dependency that installs Packwright from a commit: what stays, the repository, the commit.
PIN = re.compile(r'(packwright @ git\+(https://[^@"\s]+)@)([0-9a-f]{40})')


def _strings(value: object) -> list[str]:
    """Every string inside parsed TOML, where comments no longer exist."""
    if isinstance(value, str):
        return [value]
    items = value.values() if isinstance(value, dict) else value if isinstance(value, list) else []
    return [text for item in items for text in _strings(item)]


class PinUpdater:
    """Moves the Packwright commit a pack records to the head of the branch it follows."""

    def __init__(self, remote: RemoteRepository) -> None:
        """Ask `remote` where a branch is."""
        self.remote = remote

    def update(self, root: Path) -> tuple[str, str, str]:
        """Rewrites the commit in `root`/pyproject.toml and returns (repository, old, new).

        The branch is `[tool.packwright] branch`, or `main`. Raises, changing nothing, if no single
        commit is recorded there or the branch is older than it, as before a merge.
        """
        path = root / 'pyproject.toml'
        try:
            text = path.read_bytes().decode('utf-8')
            data = tomllib.loads(text)
        except (OSError, ValueError) as error:
            raise ConfigError(f'cannot read {path}: {error}') from error
        pins = {(m[2], m[3]) for value in _strings(data) for m in PIN.finditer(value)}
        if len(pins) != 1:
            raise ConfigError(f'{path}: expected one "packwright @ git+https://...@<commit>" dependency')
        url, old = pins.pop()
        branch = data.get('tool', {}).get('packwright', {}).get('branch', 'main')
        new = self.remote.head(url, branch)
        if new != old and self._is_older(url, new, old):
            raise ConfigError(
                f'{branch} is at {new[:7]}, which is older than the recorded {old[:7]}; is it merged yet?'
            )
        lines = text.splitlines(keepends=True)
        for number, line in enumerate(lines):
            if not line.lstrip().startswith('#'):
                lines[number] = line.replace(f'packwright @ git+{url}@{old}', f'packwright @ git+{url}@{new}')
        path.write_bytes(''.join(lines).encode('utf-8'))
        return url, old, new

    def _is_older(self, url: str, new: str, old: str) -> bool:
        """Whether `new` was made before `old`. An `old` the repository no longer has cannot be compared."""
        try:
            recorded = self.remote.committed_at(url, old)
        except ConfigError:
            return False
        return self.remote.committed_at(url, new) < recorded
