"""Small layout helper so chapters read as a grid: Book.add(key, title, icon, col, row, ...)."""

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Quest, Reward, Task
from .model import Check, Quest


class Book:
    """Collects quests of one chapter. col/row are grid cells (3 quest-units apart)."""

    def __init__(self) -> None:
        """Starts an empty chapter."""
        self.quests: list[Quest] = []

    def add(
        self,
        key: str,
        title: str,
        icon: str,
        col: float,
        row: float,
        deps: Sequence[str] = (),
        tasks: list[Task] | None = None,
        desc: Sequence[str] = (),
        rewards: Sequence[Reward] = (),
        subtitle: str | None = None,
    ) -> str:
        """Add one quest at a grid position and return its key."""
        tasks = list(tasks) if tasks else [Check()]
        desc = list(desc)
        for hint in dict.fromkeys(getattr(t, 'hint', '') for t in tasks):  # each distinct hint once, in task order
            if hint:
                desc.append(hint)
        self.quests.append(
            Quest(key, title, icon, col * 3.0, row * 3.0, list(deps), tasks, desc, list(rewards), subtitle)
        )
        return key
