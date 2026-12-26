from dataclasses import dataclass


@dataclass(frozen=True)
class ModEntry:
    """One line of the mod list."""

    slug: str
    category: str
    pin: int | None = None
