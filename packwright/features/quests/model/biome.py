from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Biome(Task):
    """Visit a biome."""

    biome: str
