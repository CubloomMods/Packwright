"""The folders of a pack that the economy build writes alone."""

import shutil
from pathlib import Path

CONFIGS = ('economy', 'skills', 'compasses', 'bestiary', 'chronicle', 'rewards')
ASSETS = ('skill_icons', 'minecraft/models', 'minecraft/atlases')


def clear(overrides: Path) -> None:
    """Removes what an earlier build wrote, so nothing the content dropped stays in the pack."""
    folders = [overrides / 'config' / 'equivalent_access' / name for name in CONFIGS]
    folders += [overrides / 'kubejs' / 'assets' / name for name in ASSETS]
    for folder in folders:
        if folder.is_dir():
            shutil.rmtree(folder)
