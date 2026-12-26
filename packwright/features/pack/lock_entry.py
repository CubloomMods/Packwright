from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from packwright.core.errors import InvalidDataError


@dataclass(frozen=True)
class LockEntry:
    """The one file the lock holds for a mod."""

    slug: str  # the mod's name in the mod list
    title: str  # display name of the mod
    project_id: int  # CurseForge project id
    file_id: int  # CurseForge file id
    file: str  # jar file name
    size: int  # bytes
    type: str  # release, beta or alpha
    category: str  # group it appears under in the mod inventory
    sides: tuple[str, ...]  # Client, Server or both
    pin: int | None = None  # file id the mod list asked for, None when the newest was chosen

    @classmethod
    def from_json(cls, row: Mapping[str, object]) -> LockEntry:
        """Reads one row of the lock file, raising if a value is missing or of the wrong kind."""
        slug, title, file, type_, category = (row.get(k) for k in ('slug', 'title', 'file', 'type', 'cat'))
        project_id, file_id, size, sides = (row.get(k) for k in ('projectID', 'fileID', 'size', 'sides'))
        pin = row.get('pin')
        if not (
            isinstance(slug, str)
            and isinstance(title, str)
            and isinstance(file, str)
            and isinstance(type_, str)
            and isinstance(category, str)
            and isinstance(project_id, int)
            and isinstance(file_id, int)
            and isinstance(size, int)
            and isinstance(sides, list)
            and all(isinstance(side, str) for side in sides)
            and (pin is None or isinstance(pin, int))
        ):
            raise InvalidDataError(f'lock file: bad row for {slug!r} (run: packwright lock)')
        return cls(slug, title, project_id, file_id, file, size, type_, category, tuple(sides), pin)

    def to_json(self) -> dict[str, object]:
        """The row as the lock file stores it."""
        row: dict[str, object] = {
            'slug': self.slug,
            'title': self.title,
            'projectID': self.project_id,
            'fileID': self.file_id,
            'file': self.file,
            'size': self.size,
            'type': self.type,
            'cat': self.category,
            'sides': list(self.sides),
        }
        if self.pin is not None:
            row['pin'] = self.pin
        return row
