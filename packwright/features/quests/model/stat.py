from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Stat(Task):
    """Done when a number Minecraft counts for the player, such as jumps, reaches a value."""

    stat: str
    value: int = 1
    hint: str = ''
