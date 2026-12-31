"""One place as its landmark file describes it."""

from dataclasses import dataclass
from pathlib import Path

from packwright.features.landmarks.model.loot_slot import LootSlot
from packwright.features.landmarks.model.resident_slot import ResidentSlot


@dataclass(frozen=True)
class Landmark:
    """A place's name, building, residents, loot and anchor."""

    # The place's id, which is its folder's name.
    id: str
    # The name players see.
    name: str
    # The saved building file.
    template: Path
    # The block that stands for the place.
    anchor: tuple[int, int, int]
    # The residents, by slot.
    residents: tuple[ResidentSlot, ...]
    # The containers, by slot.
    loot: tuple[LootSlot, ...]
    # How far around the place monsters cannot spawn; 0 when they can.
    no_monster_spawns: int
    # How far the building is moved up when placed; -1 puts its lowest layer under the ground.
    y_offset: int = 0
