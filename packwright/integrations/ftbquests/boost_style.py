"""How a pack words and pictures its boost rewards."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class BoostStyle:
    """One pack's boost rewards."""

    # The first word of every reward's tag.
    tag: str
    # Where the icons are, as the game names them.
    icons: str
    # The words the player reads, by kind.
    words: Mapping[str, str]
    # Kinds that are shares of one, shown as percentages.
    shares: tuple[str, ...] = ()
