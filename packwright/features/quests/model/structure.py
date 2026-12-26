from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Structure(Task):
    """Done when the player is inside this generated structure."""

    structure: str  # id of the structure
