"""Sanity checks that catch the mistakes that get a modpack rejected or broken."""

import os
from pathlib import Path

from .config import PackConfig
from .lock import read_lock
from .modlist import parse


def run_checks(config: PackConfig) -> list[str]:
    problems: list[str] = []
    entries = parse(Path(config.path(config.mod_list)).read_text(encoding='utf-8'))
    lock = read_lock(config)
    listed = {e.slug for e in entries}
    locked = {r['slug'] for r in lock}
    for slug in sorted(listed - locked):
        problems.append(f"'{slug}' is in the mod list but not in the lock file (run: packwright lock)")
    for slug in sorted(locked - listed):
        problems.append(f"'{slug}' is in the lock file but no longer in the mod list (run: packwright lock)")
    for root, _, files in os.walk(config.path(config.overrides)):
        for name in files:
            if name.lower().endswith('.jar'):
                problems.append(
                    f'jar in overrides: {os.path.relpath(os.path.join(root, name), config.root)} '
                    f"(third-party jars must not be redistributed; list your own in 'ownMods')"
                )
    for r in lock:
        if r['type'] not in ('release', 'beta', 'alpha'):
            problems.append(f"{r['slug']}: unexpected release type '{r['type']}'")
    if len({r['projectID'] for r in lock}) != len(lock):
        problems.append('the lock file contains the same project twice')
    return problems
