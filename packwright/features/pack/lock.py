"""Turns the mod list into an exact, pinned lock file (project id and file id for each mod)."""

import json

from packwright.core.errors import InvalidDataError
from packwright.features.pack.lock_entry import LockEntry
from packwright.shared.pack_config import PackConfig


def read_lock(config: PackConfig) -> list[LockEntry]:
    """Loads the lock file: the exact file chosen for each mod."""
    try:
        rows = json.loads(config.path(config.lock_file).read_text(encoding='utf-8'))
    except ValueError as error:
        raise InvalidDataError(f'lock file is not valid JSON: {error} (run: packwright lock)') from error
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise InvalidDataError('lock file: expected a list of mods (run: packwright lock)')
    return [LockEntry.from_json(row) for row in rows]
