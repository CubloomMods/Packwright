"""Pack configuration (packwright.json at the root of a pack)."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

LOADER_LABEL = {'neoforge': 'NeoForge', 'forge': 'Forge', 'fabric': 'Fabric', 'quilt': 'Quilt'}


@dataclass
class PackConfig:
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
        return LOADER_LABEL.get(self.loader.lower(), self.loader)

    def path(self, relative: str) -> str:
        return os.path.join(self.root, relative)

    @staticmethod
    def load(root: str = '.') -> PackConfig:
        file = os.path.join(root, 'packwright.json')
        if not os.path.exists(file):
            raise SystemExit(f'No packwright.json in {os.path.abspath(root)} (run: packwright init)')
        raw = json.loads(Path(file).read_text(encoding='utf-8'))
        known = {f for f in PackConfig.__dataclass_fields__ if f != 'root'}
        mapped = {_snake(k): v for k, v in raw.items()}
        unknown = set(mapped) - known
        if unknown:
            raise SystemExit(f'packwright.json: unknown keys {sorted(unknown)}')
        for required in ('name', 'slug', 'version'):
            if required not in mapped:
                raise SystemExit(f"packwright.json: missing '{required}'")
        return PackConfig(root=root, **mapped)


def _snake(key: str) -> str:
    out = ''
    for ch in key:
        out += '_' + ch.lower() if ch.isupper() else ch
    return out
