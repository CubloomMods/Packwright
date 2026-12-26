from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model.quest import Quest
from packwright.features.quests.model.task import Task


@dataclass
class Custom(Task):
    """Completed only by code or command (e.g. an EMC milestone); the player cannot tick it.

    A quest mod shows a bare colour wheel called "Custom" for such a task, so it carries what the player should read instead: `goal` (the
    task's title; the quest's own title when empty) and `icon` (the quest's icon when empty). The writer fills both in from the quest."""

    goal: str = ''  # words the player reads; empty uses the quest's title
    icon: str = ''  # item drawn for the task; empty uses the quest's icon

    def for_quest(self, quest: Quest) -> Custom:
        """This task with the quest's title and icon where its own are empty."""
        return Custom(self.goal or quest.title, self.icon or quest.icon)
