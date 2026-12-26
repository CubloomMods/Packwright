from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Kill(Task):
    """Done when the player has killed this creature the given number of times."""

    entity: str  # id of the creature
    count: int = 1  # how many must be killed
