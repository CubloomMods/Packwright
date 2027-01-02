"""One quest as a content file writes it."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    """A quest: its place on the map and in the chain comes from its position in the chapter."""

    # The name the quest ids come from.
    key: str
    # The words on the quest.
    title: str
    # The item the quest shows.
    icon: str
    # What completes it, such as `{"kill": "minecraft:zombie", "count": 3}`.
    check: Mapping[str, object]
    # The story line of the description.
    why: str
    # What the player is to do.
    how: str
    # Item rewards.
    gifts: tuple[str, ...] = ()
    # Number rewards, as kind and amount.
    boosts: tuple[tuple[str, float], ...] = ()
