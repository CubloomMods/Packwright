"""The human-edited mod list: one mod per line, `slug-or-projectId category [pinnedFileId]`, `#` for comments."""
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class ModEntry:
    slug: str
    category: str
    pin: Optional[int] = None


def parse(text: str) -> List[ModEntry]:
    entries: List[ModEntry] = []
    seen = set()
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            raise ValueError(f"mod list line {number}: expected 'slug category [pinnedFileId]', got '{line}'")
        pin = int(parts[2]) if len(parts) > 2 else None
        if parts[0] in seen:
            raise ValueError(f"mod list line {number}: '{parts[0]}' is listed twice")
        seen.add(parts[0])
        entries.append(ModEntry(parts[0], parts[1], pin))
    return entries
