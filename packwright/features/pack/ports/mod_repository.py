from typing import Protocol

from packwright.features.pack.mod_file import ModFile
from packwright.features.pack.mod_project import ModProject


class ModRepository(Protocol):
    """Anything that can look up mods, so tests can fake CurseForge."""

    def info(self, slug_or_id: str) -> ModProject:
        """What is known about a mod: its id, title and list of files."""

    def pick(self, project: ModProject, pin: int | None = None) -> ModFile:
        """Chooses the file to use for this pack, or the pinned one."""
