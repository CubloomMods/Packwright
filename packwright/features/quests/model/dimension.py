from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Dimension(Task):
    """Done when the player enters this dimension."""

    dimension: str  # e.g. minecraft:the_nether
