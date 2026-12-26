"""Writes a Markdown mod inventory from the lock file, grouped by category."""

from pathlib import Path

from packwright.features.pack.lock import read_lock
from packwright.shared.pack_config import PackConfig


def write_inventory(config: PackConfig) -> Path:
    """Writes the Markdown list of the pack's mods, grouped by category, and returns its path."""
    lock = read_lock(config)
    out = [
        f'# Mod Inventory ({len(lock)} mods, pinned)\n',
        f'Minecraft {config.minecraft}, {config.loader_label} {config.loader_version}. Source: `{config.lock_file}`.\n',
    ]
    current = None
    for row in sorted(lock, key=lambda r: r['cat']):
        if row['cat'] != current:
            current = row['cat']
            why = config.categories.get(current, '')
            heading = f'\n## {current}' + (f' - {why}' if why else '')
            out.append(heading + '\n\n| Mod | File | projectID | fileID | Side |\n|---|---|---|---|---|')
        side = 'client' if row['sides'] == ['Client'] else 'both'
        out.append(f'| {row["title"]} | {row["file"]} | {row["projectID"]} | {row["fileID"]} | {side} |')
    if config.inventory_notes:
        out.append('\n' + config.inventory_notes)
    target = config.path(config.inventory_file)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
    return target
