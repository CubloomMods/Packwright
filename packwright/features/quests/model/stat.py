from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Stat(Task):
    """Reach a vanilla custom statistic (e.g. minecraft:interact_with_furnace)."""

    stat: str
    value: int = 1
    hint: str = ''
