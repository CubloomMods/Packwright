"""Turns the mod list into an exact, pinned lock file (project id and file id for each mod)."""

import json

from packwright.features.pack.modlist import ModEntry, parse
from packwright.features.pack.ports import ModRepository
from packwright.shared.config import PackConfig


class LockBuilder:
    """Resolves the mod list against a mod repository."""

    def __init__(self, config: PackConfig, repository: ModRepository) -> None:
        """Lock the mods of `config` with files from `repository`."""
        self.config = config
        self.repository = repository

    def entries(self) -> list[ModEntry]:
        """The mod list."""
        return parse(self.config.path(self.config.mod_list).read_text(encoding='utf-8'))

    def build(self) -> list[dict]:
        """One row for each mod."""
        rows = []
        for entry in self.entries():
            info = self.repository.info(entry.slug)
            f = self.repository.pick(info, entry.pin)
            rows.append(
                {
                    'slug': entry.slug,
                    'title': info['title'],
                    'projectID': info['id'],
                    'fileID': f['id'],
                    'file': f['name'],
                    'size': f['filesize'],
                    'type': f['type'],
                    'cat': entry.category,
                    'sides': [v for v in f['versions'] if v in ('Client', 'Server')],
                }
            )
        return rows

    def write(self) -> list[dict]:
        """Build the rows and save the lock file."""
        rows = self.build()
        path = self.config.path(self.config.lock_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows, indent=1), encoding='utf-8', newline='\n')
        return rows


def read_lock(config: PackConfig) -> list[dict]:
    """The saved lock file."""
    return json.loads(config.path(config.lock_file).read_text(encoding='utf-8'))
