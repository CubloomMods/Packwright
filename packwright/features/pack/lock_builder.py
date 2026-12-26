import json

from packwright.features.pack.mod_entry import ModEntry
from packwright.features.pack.modlist import parse
from packwright.features.pack.ports import ModRepository
from packwright.shared.pack_config import PackConfig


class LockBuilder:
    """Chooses one exact file for each mod in the mod list, so every build uses the same files."""

    def __init__(self, config: PackConfig, repository: ModRepository) -> None:
        """Lock the mods of `config` with files from `repository`."""
        self.config = config
        self.repository = repository

    def entries(self) -> list[ModEntry]:
        """Reads the mod list the pack author edits."""
        return parse(self.config.path(self.config.mod_list).read_text(encoding='utf-8'))

    def build(self) -> list[dict]:
        """Looks up every listed mod and returns the file to use for each, without saving."""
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
        """Same as `build`, and saves the result as the lock file."""
        rows = self.build()
        path = self.config.path(self.config.lock_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows, indent=1), encoding='utf-8', newline='\n')
        return rows
