"""Checks that catch the mistakes that get a modpack rejected or broken."""

import os

from packwright.core.constants.curseforge import RELEASE_TYPES
from packwright.features.pack.lock import read_lock
from packwright.features.pack.modlist import parse
from packwright.shared.pack_config import PackConfig


def run_checks(config: PackConfig) -> list[str]:
    """One sentence for each problem between the mod list, the lock and the overrides."""
    problems: list[str] = []
    entries = parse(config.path(config.mod_list).read_text(encoding='utf-8'))
    lock = read_lock(config)
    listed = {e.slug for e in entries}
    locked = {r.slug: r for r in lock}
    for slug in sorted(listed - locked.keys()):
        problems.append(f"'{slug}' is in the mod list but not in the lock file (run: packwright lock)")
    for slug in sorted(locked.keys() - listed):
        problems.append(f"'{slug}' is in the lock file but no longer in the mod list (run: packwright lock)")
    for entry in entries:
        row = locked.get(entry.slug)
        if row is None:
            continue
        if entry.pin is not None and entry.pin != row.file_id:
            problems.append(
                f"'{entry.slug}' is pinned to file {entry.pin} but the lock file holds file {row.file_id} "
                '(run: packwright lock)'
            )
        elif entry.pin is not None and entry.pin != row.pin:
            # A lock made before pins were recorded looks the same, and `lock` fixes both.
            recorded = 'no pin' if row.pin is None else f'pin {row.pin}'
            problems.append(
                f"'{entry.slug}' is pinned to file {entry.pin} but the lock file records {recorded} "
                '(run: packwright lock)'
            )
        if entry.pin is None and row.pin is not None:
            problems.append(
                f"'{entry.slug}' is no longer pinned but the lock file was made with pin {row.pin} (run: packwright lock)"
            )
        if entry.category != row.category:
            problems.append(
                f"'{entry.slug}' is '{entry.category}' in the mod list but '{row.category}' in the lock file "
                '(run: packwright lock)'
            )
    for root, _, files in os.walk(config.path(config.overrides)):
        for name in files:
            if name.lower().endswith('.jar'):
                problems.append(
                    f'jar in overrides: {os.path.relpath(os.path.join(root, name), config.root)} '
                    f"(third-party jars must not be redistributed; list your own in 'ownMods')"
                )
    for row in lock:
        if row.type not in RELEASE_TYPES:
            problems.append(f"{row.slug}: unexpected release type '{row.type}'")
    if len({r.project_id for r in lock}) != len(lock):
        problems.append('the lock file contains the same project twice')
    return problems
