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

    key: str
    title: str
    icon: str
    x: float
    y: float
    deps: list[str] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=lambda: [Check()])
    desc: list[str] = field(default_factory=list)
    rewards: list[Reward] = field(default_factory=list)
    subtitle: str | None = None
