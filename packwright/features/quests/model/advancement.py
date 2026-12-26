from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Advancement(Task):
    """Earn an advancement."""

    advancement: str
