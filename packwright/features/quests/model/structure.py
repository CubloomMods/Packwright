from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Structure(Task):
    """Enter a structure."""

    structure: str
