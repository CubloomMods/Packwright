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

    root: str  # folder that holds packwright.json
    name: str  # pack name players see
    slug: str  # name used for the ZIP file
    version: str  # pack version
    author: str = 'Unknown'  # who made the pack
    minecraft: str = '1.21.1'  # Minecraft version the mods must support
    loader: str = 'neoforge'  # mod loader, such as neoforge
    loader_version: str = ''  # version of the loader
    project_id: int = 0  # CurseForge id of the pack, 0 until it has one
    mod_list: str = 'pack/mods.txt'  # the file that lists the mods
    lock_file: str = 'pack/mods.lock.json'  # the generated file of exact versions
    overrides: str = 'pack/overrides'  # folder copied into the player's game
    cache: str = 'cache'  # folder for downloads
    dist: str = 'dist'  # folder the ZIP is written to
    own_mods: list[str] = field(default_factory=list)  # jars you build yourself, as file patterns
    categories: dict[str, str] = field(default_factory=dict)  # what each group in the mod list is for
    inventory_file: str = 'docs/MOD_INVENTORY.md'  # where the mod inventory is written
    inventory_notes: str = ''  # text added at the end of the inventory
    landmarks: dict = field(default_factory=dict)  # the folder of places and the numbers they must meet

    @property
    def loader_label(self) -> str:
        """The loader's name as CurseForge writes it, for example `NeoForge`."""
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
