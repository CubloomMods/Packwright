"""One place a compass can be bought for."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CompassPlace:
    """What the compass page shows of a place, and how it is found: by structure ids or by a command."""

    # What a bought compass is remembered by; its first part is the heading it is listed under.
    id: str
    # Paid once.
    price: int
    # The name players see.
    name: str
    # The heading it sits under.
    category: str
    # A line about the place.
    description: str
    # Danger marks, 0 to 5.
    danger: int
    # Structure ids; the compass leads to the nearest. Empty when a command finds the place.
    structures: tuple[str, ...] = ()
    # The command that finds the place, and the storage it answers in.
    command: str = ''
    # The storage the command writes the position to.
    result: str = ''
    # Up to 6 creature ids.
    residents: tuple[str, ...] = ()
    # Up to 6 item ids.
    loot: tuple[str, ...] = ()
    # Where it is listed and can be used.
    dimensions: tuple[str, ...] = ('minecraft:overworld',)
