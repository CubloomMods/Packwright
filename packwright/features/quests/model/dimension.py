from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Dimension(Task):
    """Visit a dimension."""

    dimension: str  # e.g. minecraft:the_nether
