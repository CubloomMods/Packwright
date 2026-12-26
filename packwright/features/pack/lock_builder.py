import json

from packwright.features.pack.lock_entry import LockEntry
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

    def build(self) -> list[LockEntry]:
        """Looks up every listed mod and returns the file to use for each, without saving."""
        rows = []
        for entry in self.entries():
            project = self.repository.info(entry.slug)
            f = self.repository.pick(project, entry.pin)
            rows.append(
                LockEntry(
                    slug=entry.slug,
                    title=project.title,
                    project_id=project.id,
                    file_id=f.id,
                    file=f.name,
                    size=f.size,
                    type=f.type,
                    category=entry.category,
                    sides=tuple(v for v in f.versions if v in ('Client', 'Server')),
                    pin=entry.pin,
                )
            )
        return rows

    def write(self) -> list[LockEntry]:
        """Same as `build`, and saves the result as the lock file."""
        rows = self.build()
        path = self.config.path(self.config.lock_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([row.to_json() for row in rows], indent=1), encoding='utf-8', newline='\n')
        return rows
