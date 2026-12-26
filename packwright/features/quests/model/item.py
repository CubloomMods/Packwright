from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Item(Task):
    """Have the item in your inventory. crafted=True counts only items you crafted yourself (no looting shortcuts)."""

    item: str  # id of the item
    count: int = 1  # how many must be held
    crafted: bool = False  # True counts only items the player crafted
