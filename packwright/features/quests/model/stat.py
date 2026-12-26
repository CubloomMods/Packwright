from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Stat(Task):
    """Done when a number Minecraft counts for the player, such as jumps, reaches a value."""

    stat: str  # id of the number Minecraft counts
    value: int = 1  # the number to reach
    hint: str = ''  # sentence added to the quest text; empty adds none
