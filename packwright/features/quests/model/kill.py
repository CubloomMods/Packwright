from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Kill(Task):
    """Done when the player has killed this creature the given number of times."""

    entity: str
    count: int = 1
