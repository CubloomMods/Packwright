from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Item(Task):
    """Have the item in your inventory. crafted=True counts only items you crafted yourself (no looting shortcuts)."""

    item: str
    count: int = 1
    crafted: bool = False
