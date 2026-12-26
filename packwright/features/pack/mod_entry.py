from dataclasses import dataclass


@dataclass(frozen=True)
class ModEntry:
    """One mod the pack wants: its CurseForge name, category and, optionally, a fixed file."""

    slug: str
    category: str
    pin: int | None = None
