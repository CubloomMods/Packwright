import glob
from dataclasses import dataclass
from pathlib import Path

from packwright.core.errors import AmbiguousJarError, MissingJarError


@dataclass(frozen=True)
class InstanceLayout:
    """Where one pack keeps its test server, test client, lock file and jars."""

    root: Path
    lock_file: Path
    jar_cache: Path
    overrides: Path
    server_dir: Path
    client_dir: Path  # the folder holding the launcher's `mc` game directory
    client_game_dir: Path
    own_jar_patterns: tuple = ()  # globs relative to root: jars built by the pack's own add-ons
    loader_version: str = ''

    def own_jars(self) -> list:
        """One jar per pattern: none means it was not built, several would install a mod twice."""
        jars = []
        for pattern in self.own_jar_patterns:
            found = sorted(glob.glob(str(self.root / pattern)))
            if not found:
                raise MissingJarError('no jar matches %s: build that project first' % pattern)
            if len(found) > 1:
                raise AmbiguousJarError(
                    '%s matches %d jars (%s): name the exact file'
                    % (pattern, len(found), ', '.join(Path(f).name for f in found))
                )
            jars.append(Path(found[0]))
        return jars
