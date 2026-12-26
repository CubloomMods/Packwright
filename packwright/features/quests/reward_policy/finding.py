from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """One reward that breaks a rule of the economy."""

    kind: str  # which rule was broken
    where: str  # the reward, as chapter/quest
    other: str  # the quest or item it clashes with
    text: str  # the sentence shown to the pack author

    @property
    def key(self) -> str:
        """Stable name of the finding, as the ratchet file lists it."""
        return '%s: %s -> %s' % (self.kind, self.where, self.other)
