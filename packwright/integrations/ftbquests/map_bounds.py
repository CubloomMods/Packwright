from collections.abc import Sequence
from typing import TYPE_CHECKING

from packwright.core.constants.quests import BACKGROUND_PADDING

if TYPE_CHECKING:
    from packwright.features.quests.model import Quest
from dataclasses import dataclass


@dataclass(frozen=True)
class MapBounds:
    """Size and centre (FTB images are positioned by their centre) of a chapter's parchment, in grid units."""

    cx: float  # centre of the area, left to right
    cy: float  # centre of the area, top to bottom
    width: float  # width in quest map units
    height: float  # height in quest map units

    @classmethod
    def around(cls, quests: Sequence[Quest]) -> MapBounds:
        """The rectangle of background art that fits around all these quests."""
        xs, ys = [quest.x for quest in quests], [quest.y for quest in quests]
        return cls(
            (min(xs) + max(xs)) / 2.0,
            (min(ys) + max(ys)) / 2.0,
            (max(xs) - min(xs)) + BACKGROUND_PADDING,
            (max(ys) - min(ys)) + BACKGROUND_PADDING,
        )
