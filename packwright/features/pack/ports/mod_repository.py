from typing import Protocol


class ModRepository(Protocol):
    """Anything that can look up mods, so tests can fake CurseForge."""

    def info(self, slug_or_id: str) -> dict:
        """What is known about a mod: its id, title and list of files."""

    def pick(self, info: dict, pin: int | None = None) -> dict:
        """Chooses the file to use for this pack, or the pinned one."""
