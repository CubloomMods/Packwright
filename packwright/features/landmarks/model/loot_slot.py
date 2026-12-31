"""A group of containers that share a loot table."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LootSlot:
    """Which containers of a place take which loot table."""

    # The slot's name in the landmark file.
    name: str
    # The namespaced loot table id.
    table: str
    # Where the containers stand in the template.
    positions: tuple[tuple[int, int, int], ...]
