"""The human-edited mod list: one mod per line, `slug-or-projectId category [pinnedFileId]`, `#` for comments."""

from dataclasses import dataclass

from packwright.core.errors.errors import ModListError


@dataclass(frozen=True)
class ModEntry:
    """One line of the mod list."""

    slug: str
    category: str
    pin: int | None = None


def parse(text: str) -> list[ModEntry]:
    """The entries of a mod list; a short or repeated line is an error."""
    entries: list[ModEntry] = []
    seen: set[str] = set()
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split()
        if len(parts) < 2:
            raise ModListError(f"mod list line {number}: expected 'slug category [pinnedFileId]', got '{line}'")
        if parts[0] in seen:
            raise ModListError(f"mod list line {number}: '{parts[0]}' is listed twice")
        seen.add(parts[0])
        entries.append(ModEntry(parts[0], parts[1], int(parts[2]) if len(parts) > 2 else None))
    return entries
