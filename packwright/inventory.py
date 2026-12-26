"""Writes a Markdown mod inventory (docs/MOD_INVENTORY.md) from the lock file, grouped by category."""

import os

from .config import PackConfig
from .lock import read_lock


def write_inventory(config: PackConfig) -> str:
    lock = read_lock(config)
    out = [
        f'# Mod Inventory ({len(lock)} mods, pinned)\n',
        f'Minecraft {config.minecraft}, {config.loader_label} {config.loader_version}. Source: `{config.lock_file}`.\n',
    ]
    current = None
    for r in sorted(lock, key=lambda r: r['cat']):
        if r['cat'] != current:
            current = r['cat']
            why = config.categories.get(current, '')
            out.append(
                f'\n## {current}'
                + (f' - {why}' if why else '')
                + '\n\n| Mod | File | projectID | fileID | Side |\n|---|---|---|---|---|'
            )
        side = 'client' if r['sides'] == ['Client'] else 'both'
        out.append(f'| {r["title"]} | {r["file"]} | {r["projectID"]} | {r["fileID"]} | {side} |')
    if config.inventory_notes:
        out.append('\n' + config.inventory_notes)
    target = config.path(config.inventory_file)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    return target
