from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Flavour:
    """One way to start the game, with everything it extends already added."""

    name: str  # the name of its file
    mods: tuple[str, ...]  # CurseForge names or ids, each maybe followed by `@file id`
    projects: tuple[str, ...]  # your own mods that are always built into it
    overrides: tuple[Path, ...]  # folders copied into the game, the last one wins
    pack: Path | None = None  # the modpack it starts from, if any
