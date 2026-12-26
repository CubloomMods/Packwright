from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """One reward that breaks a rule of the economy."""

    kind: str
    where: str
    other: str
    text: str

    @property
    def key(self) -> str:
        """Stable name of the finding, as the ratchet file lists it."""
        return '%s: %s -> %s' % (self.kind, self.where, self.other)
