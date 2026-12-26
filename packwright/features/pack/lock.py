"""Turns the mod list into an exact, pinned lock file (project id and file id for each mod)."""

import json

from packwright.shared.pack_config import PackConfig


def read_lock(config: PackConfig) -> list[dict]:
    """Loads the lock file: the exact file chosen for each mod."""
    return json.loads(config.path(config.lock_file).read_text(encoding='utf-8'))
