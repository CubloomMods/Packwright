from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model.reward import Reward
    from packwright.features.quests.model.task import Task
from packwright.features.quests.model.check import Check


# ---------------------------------------------------------------- quests and chapters
@dataclass
class Quest:
    """One quest: where it sits, what it asks and what it gives."""

    key: str  # short name, unique in its chapter; its id is made from it
    title: str  # name the player sees
    icon: str  # item drawn for the quest
    x: float  # position in the quest map, left to right
    y: float  # position in the quest map, top to bottom
    deps: list[str] = field(default_factory=list)  # keys of the quests that must be done first
    tasks: list[Task] = field(default_factory=lambda: [Check()])  # what the player must do; all of them
    desc: list[str] = field(default_factory=list)  # paragraphs shown when the quest is opened
    rewards: list[Reward] = field(default_factory=list)  # what the player gets
    subtitle: str | None = None  # short line under the title, or None
