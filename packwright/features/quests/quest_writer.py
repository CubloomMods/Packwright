"""What building a quest book needs from the outside."""

from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter


class QuestWriter(Protocol):
    """Writes a quest book in a quest mod's files."""

    def write(self, chapters: Sequence[Chapter]) -> None:
        """Writes these chapters as the whole quest book, removing what was there."""
