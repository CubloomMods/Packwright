from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Biome(Task):
    """Done when the player stands in this biome."""

    biome: str  # id of the biome
