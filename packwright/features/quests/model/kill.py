from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Kill(Task):
    """Kill an entity a number of times."""

    entity: str
    count: int = 1
