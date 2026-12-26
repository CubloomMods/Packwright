from dataclasses import dataclass


@dataclass(frozen=True)
class ModEntry:
    """One mod the pack wants: its CurseForge name, category and, optionally, a fixed file."""

    slug: str  # CurseForge name or numeric id of the mod
    category: str  # group it appears under in the mod inventory
    pin: int | None = None  # exact file id to use, or None for the newest
