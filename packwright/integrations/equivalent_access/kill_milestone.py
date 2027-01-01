"""One Bestiary milestone: what further kills of a creature pay."""

from dataclasses import dataclass


@dataclass(frozen=True)
class KillMilestone:
    """When it is reached and what it pays, once."""

    # What the page calls it; a payment is remembered by this name.
    name: str
    # Kills that reach it.
    kills: int
    # Money paid.
    coins: int
