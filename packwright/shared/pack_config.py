"""Pack configuration (packwright.json at the root of a pack)."""

import json
from dataclasses import dataclass, field, fields
from pathlib import Path

from packwright.core.constants.curseforge import LOADER_LABEL
from packwright.core.errors import ConfigError

REQUIRED = ('name', 'slug', 'version')


@dataclass(frozen=True)
class PackConfig:
    """Everything a pack declares about itself. Paths are relative to `root`."""

    root: str
    name: str
    slug: str
    version: str
    author: str = 'Unknown'
    minecraft: str = '1.21.1'
    loader: str = 'neoforge'
    loader_version: str = ''
    project_id: int = 0
    mod_list: str = 'pack/mods.txt'
    lock_file: str = 'pack/mods.lock.json'
    overrides: str = 'pack/overrides'
    cache: str = 'cache'
    dist: str = 'dist'
    own_mods: list[str] = field(default_factory=list)
    categories: dict[str, str] = field(default_factory=dict)
    inventory_file: str = 'docs/MOD_INVENTORY.md'
    inventory_notes: str = ''

    @property
    def loader_label(self) -> str:
        """The loader's name as CurseForge spells it, for example `NeoForge`."""
        return LOADER_LABEL.get(self.loader.lower(), self.loader)

    def path(self, relative: str) -> Path:
        """A file or folder inside the pack."""
        return Path(self.root) / relative

    @staticmethod
    def load(root: str | Path = '.') -> PackConfig:
        """Reads packwright.json.

        Raises on a missing file, an unknown key or a missing required one.
        """
        file = Path(root) / 'packwright.json'
        if not file.exists():
            raise ConfigError(f'No packwright.json in {Path(root).resolve()} (run: packwright init)')
        mapped = {_snake(k): v for k, v in json.loads(file.read_text(encoding='utf-8')).items()}
        unknown = set(mapped) - ({f.name for f in fields(PackConfig)} - {'root'})
        if unknown:
            raise ConfigError(f'packwright.json: unknown keys {sorted(unknown)}')
        for required in REQUIRED:
            if required not in mapped:
                raise ConfigError(f"packwright.json: missing '{required}'")
        return PackConfig(root=str(root), **mapped)


def _snake(key: str) -> str:
    """Turns a JSON name like `loaderVersion` into `loader_version`."""
    return ''.join('_' + ch.lower() if ch.isupper() else ch for ch in key)
